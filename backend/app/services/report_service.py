from datetime import datetime, timedelta
from typing import Any

from sqlalchemy.orm import Session

from app.core.exceptions import BusinessException
from app.models.hook import HookLog
from app.models.test_report import TestReport, TestReportAssertion, TestReportCase
from app.repositories import collection_repository, environment_repository, hook_repository, report_repository
from app.schemas.collection import CollectionResult
from app.schemas.hook import HookLogRead
from app.schemas.report import ReportAssertionRead, ReportCaseRead, ReportListData, ReportRead


def list_reports(
    db: Session,
    *,
    project_id: int | None = None,
    collection_id: int | None = None,
    status: str | None = None,
    started_at: datetime | None = None,
    finished_at: datetime | None = None,
    page: int = 1,
    page_size: int = 10,
) -> ReportListData:
    items, total = report_repository.list_reports(
        db,
        project_id=project_id,
        collection_id=collection_id,
        status=status,
        started_at=started_at,
        finished_at=finished_at,
        page=page,
        page_size=page_size,
    )
    return ReportListData(
        items=[_build_report_read(db, item, include_cases=False) for item in items],
        total=total,
        page=page,
        page_size=page_size,
    )


def get_report(db: Session, report_id: int) -> ReportRead:
    return _build_report_read(db, get_report_or_404(db, report_id), include_cases=True)


def delete_report(db: Session, report_id: int) -> None:
    report_repository.delete_report(db, get_report_or_404(db, report_id))


def save_collection_result(
    db: Session,
    *,
    collection_id: int,
    environment_id: int | None,
    result: CollectionResult,
) -> int:
    collection = collection_repository.get_by_id(db, collection_id)
    if collection is None:
        raise BusinessException(message=f"Collection not found: {collection_id}", code=40404)

    finished_at = datetime.utcnow()
    started_at = finished_at - timedelta(milliseconds=result.duration)
    skipped_cases = max(result.total_cases - len(result.results), 0)
    pass_rate = round((result.passed_cases / result.total_cases) * 100, 2) if result.total_cases else 0
    report = report_repository.create_report(
        db,
        TestReport(
            project_id=collection.project_id,
            collection_id=collection.id,
            environment_id=environment_id,
            name=f"{collection.name} {finished_at.strftime('%Y-%m-%d %H:%M:%S')}",
            status=result.status,
            total_cases=result.total_cases,
            passed_cases=result.passed_cases,
            failed_cases=result.failed_cases,
            skipped_cases=skipped_cases,
            pass_rate=pass_rate,
            duration=result.duration,
            started_at=started_at,
            finished_at=finished_at,
        ),
    )

    for case_result in result.results:
        response = case_result.assertion_result.response or {}
        report_case = report_repository.create_report_case(
            db,
            TestReportCase(
                report_id=report.id,
                case_id=case_result.case_id,
                case_name=case_result.case_name,
                status=case_result.status,
                elapsed_time=case_result.elapsed_time,
                response_status=case_result.response_status,
                response_headers=response.get("headers") or {},
                response_body=response.get("body"),
                error_message=case_result.error,
            ),
        )
        for assertion in case_result.assertion_result.assertions:
            report_repository.create_report_assertion(
                db,
                TestReportAssertion(
                    report_case_id=report_case.id,
                    assertion_type=assertion.type,
                    expression=assertion.expression,
                    operator=assertion.operator,
                    expected=assertion.expected,
                    actual=_json_safe(assertion.actual),
                    passed=assertion.passed,
                    message=assertion.message,
                ),
            )

    for hook_result in result.hook_results:
        hook_repository.create_hook_log(
            db,
            HookLog(
                report_id=report.id,
                collection_id=hook_result.collection_id or collection_id,
                case_id=hook_result.case_id,
                hook_id=hook_result.hook_id,
                hook_type=hook_result.hook_type,
                scope_type=hook_result.scope_type,
                status=hook_result.status,
                message=hook_result.message,
                started_at=hook_result.started_at,
                finished_at=hook_result.finished_at,
                duration=hook_result.duration,
            ),
        )

    db.commit()
    return report.id


def get_report_or_404(db: Session, report_id: int) -> TestReport:
    report = report_repository.get_by_id(db, report_id)
    if report is None:
        raise BusinessException(message=f"Report not found: {report_id}", code=40404)
    return report


def _build_report_read(db: Session, report: TestReport, *, include_cases: bool) -> ReportRead:
    data = ReportRead.model_validate(report)
    collection = collection_repository.get_by_id(db, report.collection_id) if report.collection_id else None
    environment = (
        environment_repository.get_environment(db, report.environment_id)
        if report.environment_id
        else None
    )
    data.collection_name = collection.name if collection else None
    data.environment_name = environment.name if environment else None
    if include_cases:
        cases = []
        for report_case in report_repository.list_cases(db, report.id):
            case_data = ReportCaseRead.model_validate(report_case)
            case_data.assertions = [
                ReportAssertionRead.model_validate(assertion)
                for assertion in report_repository.list_assertions(db, report_case.id)
            ]
            cases.append(case_data)
        data.cases = cases
        data.hook_logs = [
            HookLogRead.model_validate(item) for item in hook_repository.list_logs_by_report(db, report.id)
        ]
    return data


def _json_safe(value: Any) -> Any:
    if isinstance(value, (str, int, float, bool)) or value is None:
        return value
    if isinstance(value, list):
        return [_json_safe(item) for item in value]
    if isinstance(value, dict):
        return {str(key): _json_safe(item) for key, item in value.items()}
    return str(value)
