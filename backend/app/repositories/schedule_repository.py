from datetime import datetime

from sqlalchemy import Select, func, select
from sqlalchemy.orm import Session

from app.models.schedule import Schedule
from app.schemas.schedule import ScheduleCreate, ScheduleUpdate


def get_by_id(db: Session, schedule_id: int) -> Schedule | None:
    return db.get(Schedule, schedule_id)


def list_schedules(
    db: Session,
    *,
    project_id: int | None = None,
    collection_id: int | None = None,
    enabled: bool | None = None,
    due_before: datetime | None = None,
    page: int = 1,
    page_size: int = 10,
) -> tuple[list[Schedule], int]:
    stmt: Select[tuple[Schedule]] = select(Schedule)
    count_stmt = select(func.count(Schedule.id))
    conditions = []
    if project_id is not None:
        conditions.append(Schedule.project_id == project_id)
    if collection_id is not None:
        conditions.append(Schedule.collection_id == collection_id)
    if enabled is not None:
        conditions.append(Schedule.enabled.is_(enabled))
    if due_before is not None:
        conditions.append(Schedule.next_run_time <= due_before)
    for condition in conditions:
        stmt = stmt.where(condition)
        count_stmt = count_stmt.where(condition)

    total = db.scalar(count_stmt) or 0
    items = db.scalars(stmt.order_by(Schedule.created_at.desc()).offset((page - 1) * page_size).limit(page_size)).all()
    return list(items), total


def create_schedule(db: Session, schedule_in: ScheduleCreate, *, next_run_time: datetime | None) -> Schedule:
    schedule = Schedule(**schedule_in.model_dump(), next_run_time=next_run_time)
    db.add(schedule)
    db.commit()
    db.refresh(schedule)
    return schedule


def update_schedule(db: Session, schedule: Schedule, schedule_in: ScheduleUpdate, *, next_run_time: datetime | None) -> Schedule:
    update_data = schedule_in.model_dump(exclude_unset=True)
    for field, value in update_data.items():
        setattr(schedule, field, value)
    if "cron_expression" in update_data or "enabled" in update_data:
        schedule.next_run_time = next_run_time
    db.add(schedule)
    db.commit()
    db.refresh(schedule)
    return schedule


def mark_enqueued(db: Session, schedule: Schedule, *, last_run_time: datetime, next_run_time: datetime | None) -> Schedule:
    schedule.last_run_time = last_run_time
    schedule.next_run_time = next_run_time
    db.add(schedule)
    db.flush()
    return schedule


def delete_schedule(db: Session, schedule: Schedule) -> None:
    db.delete(schedule)
    db.commit()
