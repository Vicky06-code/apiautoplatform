import json
from typing import Any

from sqlalchemy.orm import Session

from app.core.exceptions import BusinessException
from app.repositories import api_endpoint_repository, project_repository, test_case_repository
from app.schemas.debug import DebugSendRequest
from app.schemas.extraction import ExtractionRead
from app.schemas.test_case import (
    AssertionRead,
    TestCaseCreate,
    TestCaseExecutionResult,
    TestCaseListData,
    TestCaseRead,
    TestCaseUpdate,
)
from app.services.assertion_engine import AssertionEngine
from app.services.debug_service import send_debug_request
from app.services.parameter_extraction_service import extract_and_store
from app.services.variable import VariableResolver


def list_test_cases(
    db: Session,
    *,
    project_id: int | None = None,
    endpoint_id: int | None = None,
    name: str | None = None,
    page: int = 1,
    page_size: int = 10,
) -> TestCaseListData:
    if project_id is not None:
        ensure_project_exists(db, project_id)
    if endpoint_id is not None:
        ensure_endpoint_exists(db, endpoint_id)

    items, total = test_case_repository.list_cases(
        db,
        project_id=project_id,
        endpoint_id=endpoint_id,
        name=name,
        page=page,
        page_size=page_size,
    )
    return TestCaseListData(
        items=[_build_case_read(db, item.id) for item in items],
        total=total,
        page=page,
        page_size=page_size,
    )


def get_test_case(db: Session, case_id: int) -> TestCaseRead:
    return _build_case_read(db, get_test_case_or_404(db, case_id).id)


def create_test_case(db: Session, case_in: TestCaseCreate) -> TestCaseRead:
    ensure_project_exists(db, case_in.project_id)
    endpoint = ensure_endpoint_exists(db, case_in.endpoint_id)
    if endpoint.project_id != case_in.project_id:
        raise BusinessException(message="接口不属于当前项目", code=40001)

    test_case = test_case_repository.create_case(db, case_in)
    return _build_case_read(db, test_case.id)


def update_test_case(db: Session, case_id: int, case_in: TestCaseUpdate) -> TestCaseRead:
    test_case = get_test_case_or_404(db, case_id)
    project_id = case_in.project_id if case_in.project_id is not None else test_case.project_id
    endpoint_id = case_in.endpoint_id if case_in.endpoint_id is not None else test_case.endpoint_id

    ensure_project_exists(db, project_id)
    endpoint = ensure_endpoint_exists(db, endpoint_id)
    if endpoint.project_id != project_id:
        raise BusinessException(message="接口不属于当前项目", code=40001)

    test_case = test_case_repository.update_case(db, test_case, case_in)
    return _build_case_read(db, test_case.id)


def delete_test_case(db: Session, case_id: int) -> None:
    test_case = get_test_case_or_404(db, case_id)
    test_case_repository.delete_case(db, test_case)


async def execute_test_case(
    db: Session,
    case_id: int,
    environment_id: int | None = None,
    runtime_variables: dict[str, Any] | None = None,
) -> TestCaseExecutionResult:
    test_case = get_test_case_or_404(db, case_id)
    if not test_case.enabled:
        raise BusinessException(message="测试用例已禁用，无法执行", code=40002)

    endpoint = ensure_endpoint_exists(db, test_case.endpoint_id)
    assertions = test_case_repository.list_assertions(db, test_case.id, enabled_only=True)
    resolver = VariableResolver.from_environment(
        db,
        environment_id=environment_id,
        project_id=test_case.project_id,
        runtime_variables=runtime_variables,
    )
    request_url = endpoint.url or endpoint.path
    if not endpoint.url:
        base_url = resolver.get_value("baseUrl") or resolver.get_value("base_url") or ""
        if base_url:
            request_url = f"{base_url.rstrip('/')}/{endpoint.path.lstrip('/')}"

    debug_payload = DebugSendRequest(
        project_id=test_case.project_id,
        method=endpoint.method,
        url=resolver.resolve(request_url),
        headers=resolver.resolve({**(endpoint.headers or {}), **(test_case.headers or {})}),
        query_params=resolver.resolve({**(endpoint.query_params or {}), **(test_case.query_params or {})}),
        body=resolver.resolve(test_case.body or endpoint.body or {}),
        body_type="json",
        timeout=30,
    )

    debug_result = await send_debug_request(debug_payload)
    extracted_variables = extract_and_store(
        db,
        case_id=test_case.id,
        environment_id=environment_id,
        response_body=debug_result.body,
    )
    if runtime_variables is not None:
        runtime_variables.update(extracted_variables)
    context = {
        "status_code": debug_result.status_code,
        "elapsed_time": debug_result.elapsed_time,
        "response_headers": debug_result.headers,
        "response_body": debug_result.body,
        "response_text": _response_to_text(debug_result.body),
        "error": debug_result.error,
    }
    assertion_results = AssertionEngine().evaluate(assertions, context)
    passed_count = len([result for result in assertion_results if result.passed])
    failed_count = len(assertion_results) - passed_count

    return TestCaseExecutionResult(
        status_code=debug_result.status_code,
        elapsed_time=debug_result.elapsed_time,
        response={
            "success": debug_result.success,
            "headers": debug_result.headers,
            "body": debug_result.body,
            "error": debug_result.error,
        },
        assertions=assertion_results,
        total=len(assertion_results),
        passed_count=passed_count,
        failed_count=failed_count,
        passed=debug_result.success and failed_count == 0,
        extracted_variables=extracted_variables,
    )


def get_test_case_or_404(db: Session, case_id: int):
    test_case = test_case_repository.get_by_id(db, case_id)
    if test_case is None:
        raise BusinessException(message=f"测试用例不存在: {case_id}", code=40404)
    return test_case


def ensure_project_exists(db: Session, project_id: int):
    project = project_repository.get_by_id(db, project_id)
    if project is None:
        raise BusinessException(message=f"项目不存在: {project_id}", code=40404)
    return project


def ensure_endpoint_exists(db: Session, endpoint_id: int):
    endpoint = api_endpoint_repository.get_by_id(db, endpoint_id)
    if endpoint is None:
        raise BusinessException(message=f"接口不存在: {endpoint_id}", code=40404)
    return endpoint


def _build_case_read(db: Session, case_id: int) -> TestCaseRead:
    test_case = get_test_case_or_404(db, case_id)
    data = TestCaseRead.model_validate(test_case)
    data.assertions = [
        AssertionRead.model_validate(assertion) for assertion in test_case_repository.list_assertions(db, case_id)
    ]
    data.extractions = [
        ExtractionRead.model_validate(extraction) for extraction in test_case_repository.list_extractions(db, case_id)
    ]
    return data


def _response_to_text(body: Any) -> str:
    if isinstance(body, str):
        return body
    return json.dumps(body, ensure_ascii=False)
