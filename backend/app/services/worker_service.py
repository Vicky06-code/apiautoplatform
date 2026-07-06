from sqlalchemy.orm import Session

from app.core.exceptions import BusinessException
from app.repositories import queue_repository
from app.schemas.collection import ExecutionConfig
from app.schemas.execution_queue import QueueRead
from app.services import report_service
from app.services.execution import ExecutionEngine
from app.services.queue_service import _build_queue_read, get_queue_or_404


class WorkerService:
    def __init__(self, db: Session) -> None:
        self.db = db

    async def process_next(self) -> QueueRead | None:
        item = queue_repository.get_next_pending(self.db)
        if item is None:
            return None
        return await self.process_queue(item.id)

    async def process_queue(self, queue_id: int) -> QueueRead:
        item = get_queue_or_404(self.db, queue_id)
        if item.status not in {"Pending", "Failed"}:
            raise BusinessException(message=f"Queue item is not executable: {item.status}", code=40001)

        queue_repository.mark_running(self.db, item)
        self.db.commit()
        try:
            result = await ExecutionEngine(self.db).run_collection(
                item.collection_id,
                environment_id=None,
                config=ExecutionConfig(continue_on_failure=True),
            )
            report_service.save_collection_result(
                self.db,
                collection_id=item.collection_id,
                environment_id=None,
                result=result,
            )
            queue_repository.mark_finished(self.db, item, status="Success")
        except Exception:
            queue_repository.increment_retry(self.db, item)
            queue_repository.mark_finished(self.db, item, status="Failed")
            raise
        return _build_queue_read(self.db, item.id)
