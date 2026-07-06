from datetime import datetime

from sqlalchemy.orm import Session

from app.repositories import hook_repository
from app.services.execution.context import ExecutionContext
from app.services.hooks.base import HookExecutionResult
from app.services.hooks.script_engine import ScriptEngine


class HookManager:
    def __init__(self, db: Session) -> None:
        self.db = db
        self.script_engine = ScriptEngine()

    def run_hooks(
        self,
        context: ExecutionContext,
        *,
        project_id: int,
        scope_type: str,
        scope_id: int,
        hook_type: str,
        collection_id: int | None = None,
        case_id: int | None = None,
    ) -> list[HookExecutionResult]:
        hooks = hook_repository.list_enabled_hooks(
            self.db,
            project_id=project_id,
            scope_type=scope_type,
            scope_id=scope_id,
            hook_type=hook_type,
        )
        results = []
        for hook in hooks:
            started_at = datetime.utcnow()
            status = "PASS"
            message = None
            try:
                message = self.script_engine.execute(hook, context)
            except Exception as exc:
                status = "FAIL"
                message = str(exc)
            finished_at = datetime.utcnow()
            result = HookExecutionResult(
                hook_id=hook.id,
                hook_type=hook.hook_type,
                scope_type=hook.scope_type,
                collection_id=collection_id,
                case_id=case_id,
                status=status,
                message=message,
                started_at=started_at,
                finished_at=finished_at,
                duration=round((finished_at - started_at).total_seconds() * 1000, 2),
                metadata={"script_type": hook.script_type, "script_content": hook.script_content},
            )
            context.hook_results.append(result)
            results.append(result)
        return results
