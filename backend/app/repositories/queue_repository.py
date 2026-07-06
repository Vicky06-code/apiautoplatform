from datetime import datetime

from sqlalchemy import Select, func, select
from sqlalchemy.orm import Session

from app.models.execution_queue import ExecutionQueue


def get_by_id(db: Session, queue_id: int) -> ExecutionQueue | None:
    return db.get(ExecutionQueue, queue_id)


def list_queues(
    db: Session,
    *,
    status: str | None = None,
    schedule_id: int | None = None,
    collection_id: int | None = None,
    page: int = 1,
    page_size: int = 10,
) -> tuple[list[ExecutionQueue], int]:
    stmt: Select[tuple[ExecutionQueue]] = select(ExecutionQueue)
    count_stmt = select(func.count(ExecutionQueue.id))
    conditions = []
    if status:
        conditions.append(ExecutionQueue.status == status)
    if schedule_id is not None:
        conditions.append(ExecutionQueue.schedule_id == schedule_id)
    if collection_id is not None:
        conditions.append(ExecutionQueue.collection_id == collection_id)
    for condition in conditions:
        stmt = stmt.where(condition)
        count_stmt = count_stmt.where(condition)

    total = db.scalar(count_stmt) or 0
    items = db.scalars(
        stmt.order_by(ExecutionQueue.created_at.desc()).offset((page - 1) * page_size).limit(page_size)
    ).all()
    return list(items), total


def count_by_status(db: Session, status: str) -> int:
    return db.scalar(select(func.count(ExecutionQueue.id)).where(ExecutionQueue.status == status)) or 0


def get_next_pending(db: Session) -> ExecutionQueue | None:
    return db.scalar(
        select(ExecutionQueue)
        .where(ExecutionQueue.status == "Pending")
        .order_by(ExecutionQueue.created_at.asc())
        .limit(1)
    )


def enqueue(db: Session, *, schedule_id: int | None, collection_id: int) -> ExecutionQueue:
    item = ExecutionQueue(schedule_id=schedule_id, collection_id=collection_id, status="Pending")
    db.add(item)
    db.flush()
    return item


def mark_running(db: Session, item: ExecutionQueue) -> ExecutionQueue:
    item.status = "Running"
    item.started_at = datetime.utcnow()
    db.add(item)
    db.flush()
    return item


def mark_finished(db: Session, item: ExecutionQueue, *, status: str) -> ExecutionQueue:
    item.status = status
    item.finished_at = datetime.utcnow()
    db.add(item)
    db.commit()
    db.refresh(item)
    return item


def increment_retry(db: Session, item: ExecutionQueue) -> ExecutionQueue:
    item.retry_count += 1
    db.add(item)
    db.flush()
    return item
