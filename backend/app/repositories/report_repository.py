from datetime import datetime

from sqlalchemy import Select, func, select
from sqlalchemy.orm import Session

from app.models.test_report import TestReport, TestReportAssertion, TestReportCase


def get_by_id(db: Session, report_id: int) -> TestReport | None:
    return db.get(TestReport, report_id)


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
) -> tuple[list[TestReport], int]:
    stmt: Select[tuple[TestReport]] = select(TestReport)
    count_stmt = select(func.count(TestReport.id))
    conditions = []
    if project_id is not None:
        conditions.append(TestReport.project_id == project_id)
    if collection_id is not None:
        conditions.append(TestReport.collection_id == collection_id)
    if status:
        conditions.append(TestReport.status == status)
    if started_at is not None:
        conditions.append(TestReport.created_at >= started_at)
    if finished_at is not None:
        conditions.append(TestReport.created_at <= finished_at)
    for condition in conditions:
        stmt = stmt.where(condition)
        count_stmt = count_stmt.where(condition)

    total = db.scalar(count_stmt) or 0
    items = db.scalars(
        stmt.order_by(TestReport.created_at.desc()).offset((page - 1) * page_size).limit(page_size)
    ).all()
    return list(items), total


def list_latest_reports(db: Session, *, limit: int = 5) -> list[TestReport]:
    return list(db.scalars(select(TestReport).order_by(TestReport.created_at.desc()).limit(limit)).all())


def count_reports(db: Session) -> int:
    return db.scalar(select(func.count(TestReport.id))) or 0


def create_report(db: Session, report: TestReport) -> TestReport:
    db.add(report)
    db.flush()
    return report


def create_report_case(db: Session, report_case: TestReportCase) -> TestReportCase:
    db.add(report_case)
    db.flush()
    return report_case


def create_report_assertion(db: Session, assertion: TestReportAssertion) -> TestReportAssertion:
    db.add(assertion)
    db.flush()
    return assertion


def list_cases(db: Session, report_id: int) -> list[TestReportCase]:
    return list(db.scalars(select(TestReportCase).where(TestReportCase.report_id == report_id).order_by(TestReportCase.id.asc())).all())


def list_assertions(db: Session, report_case_id: int) -> list[TestReportAssertion]:
    return list(
        db.scalars(
            select(TestReportAssertion)
            .where(TestReportAssertion.report_case_id == report_case_id)
            .order_by(TestReportAssertion.id.asc())
        ).all()
    )


def delete_report(db: Session, report: TestReport) -> None:
    report_case_ids = [item.id for item in list_cases(db, report.id)]
    if report_case_ids:
        db.query(TestReportAssertion).filter(TestReportAssertion.report_case_id.in_(report_case_ids)).delete(
            synchronize_session=False
        )
    db.query(TestReportCase).filter(TestReportCase.report_id == report.id).delete(synchronize_session=False)
    db.delete(report)
    db.commit()
