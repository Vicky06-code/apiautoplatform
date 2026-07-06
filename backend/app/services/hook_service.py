from sqlalchemy.orm import Session

from app.core.exceptions import BusinessException
from app.repositories import collection_repository, hook_repository, project_repository, test_case_repository
from app.schemas.hook import HookCreate, HookListData, HookRead, HookUpdate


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
) -> HookListData:
    items, total = hook_repository.list_hooks(
        db,
        project_id=project_id,
        scope_type=scope_type,
        scope_id=scope_id,
        hook_type=hook_type,
        enabled=enabled,
        page=page,
        page_size=page_size,
    )
    return HookListData(
        items=[HookRead.model_validate(item) for item in items],
        total=total,
        page=page,
        page_size=page_size,
    )


def get_hook(db: Session, hook_id: int) -> HookRead:
    return HookRead.model_validate(get_hook_or_404(db, hook_id))


def create_hook(db: Session, hook_in: HookCreate) -> HookRead:
    validate_hook_scope(db, hook_in.project_id, hook_in.scope_type, hook_in.scope_id)
    hook = hook_repository.create_hook(db, hook_in)
    return HookRead.model_validate(hook)


def update_hook(db: Session, hook_id: int, hook_in: HookUpdate) -> HookRead:
    hook = get_hook_or_404(db, hook_id)
    project_id = hook_in.project_id if hook_in.project_id is not None else hook.project_id
    scope_type = hook_in.scope_type if hook_in.scope_type is not None else hook.scope_type
    scope_id = hook_in.scope_id if hook_in.scope_id is not None else hook.scope_id
    validate_hook_scope(db, project_id, scope_type, scope_id)
    hook = hook_repository.update_hook(db, hook, hook_in)
    return HookRead.model_validate(hook)


def delete_hook(db: Session, hook_id: int) -> None:
    hook_repository.delete_hook(db, get_hook_or_404(db, hook_id))


def get_hook_or_404(db: Session, hook_id: int):
    hook = hook_repository.get_by_id(db, hook_id)
    if hook is None:
        raise BusinessException(message=f"Hook not found: {hook_id}", code=40404)
    return hook


def validate_hook_scope(db: Session, project_id: int, scope_type: str, scope_id: int) -> None:
    if project_repository.get_by_id(db, project_id) is None:
        raise BusinessException(message=f"Project not found: {project_id}", code=40404)
    if scope_type == "collection":
        collection = collection_repository.get_by_id(db, scope_id)
        if collection is None:
            raise BusinessException(message=f"Collection not found: {scope_id}", code=40404)
        if collection.project_id != project_id:
            raise BusinessException(message="Collection does not belong to project", code=40001)
    elif scope_type == "testcase":
        test_case = test_case_repository.get_by_id(db, scope_id)
        if test_case is None:
            raise BusinessException(message=f"TestCase not found: {scope_id}", code=40404)
        if test_case.project_id != project_id:
            raise BusinessException(message="TestCase does not belong to project", code=40001)
    else:
        raise BusinessException(message=f"Unsupported scope_type: {scope_type}", code=40001)
