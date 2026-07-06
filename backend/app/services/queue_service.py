from sqlalchemy.orm import Session

from app.core.exceptions import BusinessException
from app.repositories import collection_repository, queue_repository
from app.schemas.execution_queue import QueueListData, QueueRead


def list_queues(
    db: Session,
    *,
    status: str | None = None,
    schedule_id: int | None = None,
    collection_id: int | None = None,
    page: int = 1,
    page_size: int = 10,
) -> QueueListData:
    items, total = queue_repository.list_queues(
        db,
        status=status,
        schedule_id=schedule_id,
        collection_id=collection_id,
        page=page,
        page_size=page_size,
    )
    return QueueListData(
        items=[_build_queue_read(db, item.id) for item in items],
        total=total,
        page=page,
        page_size=page_size,
    )


def get_queue(db: Session, queue_id: int) -> QueueRead:
    return _build_queue_read(db, get_queue_or_404(db, queue_id).id)


def enqueue_collection(db: Session, *, collection_id: int, schedule_id: int | None = None) -> int:
    collection = collection_repository.get_by_id(db, collection_id)
    if collection is None:
        raise BusinessException(message=f"Collection not found: {collection_id}", code=40404)
    item = queue_repository.enqueue(db, schedule_id=schedule_id, collection_id=collection_id)
    db.commit()
    return item.id


def get_queue_or_404(db: Session, queue_id: int):
    item = queue_repository.get_by_id(db, queue_id)
    if item is None:
        raise BusinessException(message=f"Queue item not found: {queue_id}", code=40404)
    return item


def _build_queue_read(db: Session, queue_id: int) -> QueueRead:
    item = get_queue_or_404(db, queue_id)
    data = QueueRead.model_validate(item)
    collection = collection_repository.get_by_id(db, item.collection_id)
    data.collection_name = collection.name if collection else None
    return data
