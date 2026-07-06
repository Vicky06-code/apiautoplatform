from typing import Annotated

from fastapi import APIRouter, Depends, Path, Query
from sqlalchemy.orm import Session

from app.db.session import get_db
from app.schemas.hook import HookCreate, HookListData, HookRead, HookUpdate
from app.schemas.response import ApiResponse
from app.services import hook_service

router = APIRouter(prefix="/hooks")


@router.get("", summary="Get hook list")
def list_hooks(
    db: Annotated[Session, Depends(get_db)],
    project_id: Annotated[int | None, Query(gt=0, description="Project ID")] = None,
    scope_type: Annotated[str | None, Query(description="collection or testcase")] = None,
    scope_id: Annotated[int | None, Query(gt=0, description="Scope ID")] = None,
    hook_type: Annotated[str | None, Query(description="pre or post")] = None,
    enabled: Annotated[bool | None, Query(description="Enabled")] = None,
    page: Annotated[int, Query(ge=1)] = 1,
    page_size: Annotated[int, Query(ge=1, le=100)] = 10,
) -> ApiResponse[HookListData]:
    return ApiResponse.success(
        hook_service.list_hooks(
            db,
            project_id=project_id,
            scope_type=scope_type,
            scope_id=scope_id,
            hook_type=hook_type,
            enabled=enabled,
            page=page,
            page_size=page_size,
        )
    )


@router.get("/{hook_id}", summary="Get hook detail")
def get_hook(
    db: Annotated[Session, Depends(get_db)],
    hook_id: Annotated[int, Path(gt=0, description="Hook ID")],
) -> ApiResponse[HookRead]:
    return ApiResponse.success(hook_service.get_hook(db, hook_id))


@router.post("", summary="Create hook")
def create_hook(
    hook_in: HookCreate,
    db: Annotated[Session, Depends(get_db)],
) -> ApiResponse[HookRead]:
    return ApiResponse.success(hook_service.create_hook(db, hook_in), message="Hook created")


@router.put("/{hook_id}", summary="Update hook")
def update_hook(
    hook_in: HookUpdate,
    db: Annotated[Session, Depends(get_db)],
    hook_id: Annotated[int, Path(gt=0, description="Hook ID")],
) -> ApiResponse[HookRead]:
    return ApiResponse.success(hook_service.update_hook(db, hook_id, hook_in), message="Hook updated")


@router.delete("/{hook_id}", summary="Delete hook")
def delete_hook(
    db: Annotated[Session, Depends(get_db)],
    hook_id: Annotated[int, Path(gt=0, description="Hook ID")],
) -> ApiResponse[None]:
    hook_service.delete_hook(db, hook_id)
    return ApiResponse.success(message="Hook deleted")
