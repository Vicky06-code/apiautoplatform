from time import perf_counter

from sqlalchemy.orm import Session

from app.core.exceptions import BusinessException
from app.repositories import collection_repository
from app.schemas.collection import CollectionResult, ExecutionConfig
from app.services.execution.case_executor import CaseExecutor
from app.services.execution.context import ExecutionContext


class ExecutionEngine:
    def __init__(self, db: Session) -> None:
        self.db = db
        self.case_executor = CaseExecutor(db)

    async def run_collection(
        self,
        collection_id: int,
        *,
        environment_id: int | None = None,
        config: ExecutionConfig | None = None,
    ) -> CollectionResult:
        collection = collection_repository.get_by_id(self.db, collection_id)
        if collection is None:
            raise BusinessException(message=f"测试集合不存在: {collection_id}", code=40404)
        if not collection.enabled:
            raise BusinessException(message="测试集合已禁用，无法执行", code=40002)

        context = ExecutionContext(environment_id=environment_id, config=config or ExecutionConfig())
        collection_cases = collection_repository.list_cases(self.db, collection_id, enabled_only=True)
        start = perf_counter()
        results = []

        for collection_case in collection_cases:
            result = await self.case_executor.execute(collection_case.case_id, context)
            results.append(result)
            if result.status != "PASS" and not context.config.continue_on_failure:
                break

        duration = round((perf_counter() - start) * 1000, 2)
        passed_cases = len([item for item in results if item.status == "PASS"])
        failed_cases = len(results) - passed_cases
        status = "PASS" if failed_cases == 0 and len(results) == len(collection_cases) else "FAIL"

        return CollectionResult(
            collection_name=collection.name,
            total_cases=len(collection_cases),
            passed_cases=passed_cases,
            failed_cases=failed_cases,
            duration=duration,
            status=status,
            results=results,
            context={"environment_id": environment_id, "continue_on_failure": context.config.continue_on_failure},
        )
