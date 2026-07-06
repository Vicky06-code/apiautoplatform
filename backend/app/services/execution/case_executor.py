from sqlalchemy.orm import Session

from app.repositories import test_case_repository
from app.schemas.collection import CaseResult
from app.schemas.test_case import TestCaseExecutionResult
from app.services.execution.context import ExecutionContext
from app.services import test_case_service


class CaseExecutor:
    def __init__(self, db: Session) -> None:
        self.db = db

    async def execute(self, case_id: int, context: ExecutionContext) -> CaseResult:
        context.current_case_id = case_id
        test_case = self.get_case(case_id)
        case_name = test_case.name if test_case is not None else f"Case {case_id}"

        try:
            result = await test_case_service.execute_test_case(
                self.db,
                case_id,
                environment_id=context.environment_id,
                runtime_variables=context.runtime_variables,
            )
            context.runtime_variables.update(result.extracted_variables)
            status = "PASS" if result.passed else "FAIL"
            case_result = CaseResult(
                case_id=case_id,
                case_name=case_name,
                status=status,
                elapsed_time=result.elapsed_time,
                assertion_result=result,
                response_status=result.status_code,
                error=result.response.get("error"),
            )
        except Exception as exc:
            case_result = CaseResult(
                case_id=case_id,
                case_name=case_name,
                status="FAIL",
                elapsed_time=0,
                assertion_result=TestCaseExecutionResult(
                    status_code=None,
                    elapsed_time=0,
                    response={"success": False, "headers": {}, "body": None, "error": str(exc)},
                    assertions=[],
                    total=0,
                    passed_count=0,
                    failed_count=0,
                    passed=False,
                    extracted_variables={},
                ),
                response_status=None,
                error=str(exc),
            )
        context.results.append(case_result)
        return case_result

    def get_case(self, case_id: int):
        return test_case_repository.get_by_id(self.db, case_id)
