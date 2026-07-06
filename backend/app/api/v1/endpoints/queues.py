from typing import Annotated

from fastapi import APIRouter, Depends, Path, Query
from sqlalchemy.orm import Session

from app.db.session import get_db
from app.schemas.execution_queue import QueueListData, QueueRead
from app.schemas.response import ApiResponse
from app.services import queue_service
from app.services.worker_service import WorkerService

router = APIRouter(prefix="/queues")


@router.get("", summary="Get execution queue list")
def list_queues(
    db: Annotated[Session, Depends(get_db)],
    status: Annotated[str | None, Query(description="Pending/Running/Success/Failed/Canceled")] = None,
    schedule_id: Annotated[int | None, Query(gt=0)] = None,
    collection_id: Annotated[int | None, Query(gt=0)] = None,
    page: Annotated[int, Query(ge=1)] = 1,
    page_size: Annotated[int, Query(ge=1, le=100)] = 10,
) -> ApiResponse[QueueListData]:
    return ApiResponse.success(
        queue_service.list_queues(
            db,
            status=status,
            schedule_id=schedule_id,
            collection_id=collection_id,
            page=page,
            page_size=page_size,
        )
    )


@router.post("/process-next", summary="Worker processes next pending queue item")
async def process_next_queue(db: Annotated[Session, Depends(get_db)]) -> ApiResponse[QueueRead | None]:
    return ApiResponse.success(await WorkerService(db).process_next(), message="Worker processed next queue item")


@router.get("/{queue_id}", summary="Get execution queue detail")
def get_queue(
    db: Annotated[Session, Depends(get_db)],
    queue_id: Annotated[int, Path(gt=0)],
) -> ApiResponse[QueueRead]:
    return ApiResponse.success(queue_service.get_queue(db, queue_id))
