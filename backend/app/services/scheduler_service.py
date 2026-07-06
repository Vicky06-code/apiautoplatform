from datetime import datetime, timedelta

from sqlalchemy.orm import Session

from app.core.exceptions import BusinessException
from app.repositories import collection_repository, project_repository, schedule_repository
from app.schemas.schedule import RunPendingResult, ScheduleCreate, ScheduleListData, ScheduleRead, ScheduleUpdate
from app.services import queue_service


def list_schedules(
    db: Session,
    *,
    project_id: int | None = None,
    collection_id: int | None = None,
    enabled: bool | None = None,
    page: int = 1,
    page_size: int = 10,
) -> ScheduleListData:
    items, total = schedule_repository.list_schedules(
        db,
        project_id=project_id,
        collection_id=collection_id,
        enabled=enabled,
        page=page,
        page_size=page_size,
    )
    return ScheduleListData(
        items=[_build_schedule_read(db, item.id) for item in items],
        total=total,
        page=page,
        page_size=page_size,
    )


def get_schedule(db: Session, schedule_id: int) -> ScheduleRead:
    return _build_schedule_read(db, get_schedule_or_404(db, schedule_id).id)


def create_schedule(db: Session, schedule_in: ScheduleCreate) -> ScheduleRead:
    _validate_schedule_scope(db, schedule_in.project_id, schedule_in.collection_id)
    schedule = schedule_repository.create_schedule(
        db,
        schedule_in,
        next_run_time=_calculate_next_run(schedule_in.cron_expression, enabled=schedule_in.enabled),
    )
    return _build_schedule_read(db, schedule.id)


def update_schedule(db: Session, schedule_id: int, schedule_in: ScheduleUpdate) -> ScheduleRead:
    schedule = get_schedule_or_404(db, schedule_id)
    project_id = schedule_in.project_id if schedule_in.project_id is not None else schedule.project_id
    collection_id = schedule_in.collection_id if schedule_in.collection_id is not None else schedule.collection_id
    cron_expression = schedule_in.cron_expression if schedule_in.cron_expression is not None else schedule.cron_expression
    enabled = schedule_in.enabled if schedule_in.enabled is not None else schedule.enabled
    _validate_schedule_scope(db, project_id, collection_id)
    schedule = schedule_repository.update_schedule(
        db,
        schedule,
        schedule_in,
        next_run_time=_calculate_next_run(cron_expression, enabled=enabled),
    )
    return _build_schedule_read(db, schedule.id)


def delete_schedule(db: Session, schedule_id: int) -> None:
    schedule_repository.delete_schedule(db, get_schedule_or_404(db, schedule_id))


def run_pending(db: Session) -> RunPendingResult:
    now = datetime.utcnow()
    schedules, _ = schedule_repository.list_schedules(db, enabled=True, due_before=now, page=1, page_size=100)
    queue_ids = []
    for schedule in schedules:
        queue_ids.append(queue_service.enqueue_collection(db, collection_id=schedule.collection_id, schedule_id=schedule.id))
        schedule_repository.mark_enqueued(
            db,
            schedule,
            last_run_time=now,
            next_run_time=_calculate_next_run(schedule.cron_expression, enabled=schedule.enabled),
        )
    db.commit()
    return RunPendingResult(enqueued_count=len(queue_ids), queue_ids=queue_ids)


def get_schedule_or_404(db: Session, schedule_id: int):
    schedule = schedule_repository.get_by_id(db, schedule_id)
    if schedule is None:
        raise BusinessException(message=f"Schedule not found: {schedule_id}", code=40404)
    return schedule


def _validate_schedule_scope(db: Session, project_id: int, collection_id: int) -> None:
    if project_repository.get_by_id(db, project_id) is None:
        raise BusinessException(message=f"Project not found: {project_id}", code=40404)
    collection = collection_repository.get_by_id(db, collection_id)
    if collection is None:
        raise BusinessException(message=f"Collection not found: {collection_id}", code=40404)
    if collection.project_id != project_id:
        raise BusinessException(message="Collection does not belong to project", code=40001)


def _build_schedule_read(db: Session, schedule_id: int) -> ScheduleRead:
    schedule = get_schedule_or_404(db, schedule_id)
    data = ScheduleRead.model_validate(schedule)
    collection = collection_repository.get_by_id(db, schedule.collection_id)
    data.collection_name = collection.name if collection else None
    return data


def _calculate_next_run(cron_expression: str, *, enabled: bool) -> datetime | None:
    if not enabled:
        return None
    # Placeholder cron adapter: keeps the persistence contract stable until APScheduler/Celery is introduced.
    return datetime.utcnow() + timedelta(hours=1)
