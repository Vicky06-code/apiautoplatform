from sqlalchemy import Select, func, select
from sqlalchemy.orm import Session

from app.models.hook import Hook, HookLog
from app.schemas.hook import HookCreate, HookUpdate


def get_by_id(db: Session, hook_id: int) -> Hook | None:
    return db.get(Hook, hook_id)


def list_hooks(
    db: Session,
    *,
    project_id: int | None = None,
    scope_type: str | None = None,
    scope_id: int | None = None,
    hook_type: str | None = None,
    enabled: bool | None = None,
    page: int = 1,
    page_size: int = 10,
) -> tuple[list[Hook], int]:
    stmt: Select[tuple[Hook]] = select(Hook)
    count_stmt = select(func.count(Hook.id))
    conditions = []
    if project_id is not None:
        conditions.append(Hook.project_id == project_id)
    if scope_type:
        conditions.append(Hook.scope_type == scope_type)
    if scope_id is not None:
        conditions.append(Hook.scope_id == scope_id)
    if hook_type:
        conditions.append(Hook.hook_type == hook_type)
    if enabled is not None:
        conditions.append(Hook.enabled.is_(enabled))
    for condition in conditions:
        stmt = stmt.where(condition)
        count_stmt = count_stmt.where(condition)

    total = db.scalar(count_stmt) or 0
    items = db.scalars(stmt.order_by(Hook.created_at.desc()).offset((page - 1) * page_size).limit(page_size)).all()
    return list(items), total


def list_enabled_hooks(
    db: Session,
    *,
    project_id: int,
    scope_type: str,
    scope_id: int,
    hook_type: str,
) -> list[Hook]:
    return list(
        db.scalars(
            select(Hook)
            .where(
                Hook.project_id == project_id,
                Hook.scope_type == scope_type,
                Hook.scope_id == scope_id,
                Hook.hook_type == hook_type,
                Hook.enabled.is_(True),
            )
            .order_by(Hook.id.asc())
        ).all()
    )


def create_hook(db: Session, hook_in: HookCreate) -> Hook:
    hook = Hook(**hook_in.model_dump())
    db.add(hook)
    db.commit()
    db.refresh(hook)
    return hook


def update_hook(db: Session, hook: Hook, hook_in: HookUpdate) -> Hook:
    update_data = hook_in.model_dump(exclude_unset=True)
    for field, value in update_data.items():
        setattr(hook, field, value)
    db.add(hook)
    db.commit()
    db.refresh(hook)
    return hook


def delete_hook(db: Session, hook: Hook) -> None:
    db.delete(hook)
    db.commit()


def create_hook_log(db: Session, hook_log: HookLog) -> HookLog:
    db.add(hook_log)
    db.flush()
    return hook_log


def list_logs_by_report(db: Session, report_id: int) -> list[HookLog]:
    return list(db.scalars(select(HookLog).where(HookLog.report_id == report_id).order_by(HookLog.id.asc())).all())
