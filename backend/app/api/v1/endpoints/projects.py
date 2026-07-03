from typing import Annotated

from fastapi import APIRouter, Depends, Path, Query
from sqlalchemy.orm import Session

from app.db.session import get_db
from app.schemas.project import ProjectCreate, ProjectListData, ProjectRead, ProjectUpdate
from app.schemas.response import ApiResponse
from app.services import project_service

router = APIRouter(prefix="/projects")


@router.get("", summary="获取项目列表")
def list_projects(
    db: Annotated[Session, Depends(get_db)],
    name: Annotated[str | None, Query(description="项目名称模糊搜索")] = None,
    page: Annotated[int, Query(ge=1, description="页码")] = 1,
    page_size: Annotated[int, Query(ge=1, le=100, description="每页数量")] = 10,
) -> ApiResponse[ProjectListData]:
    data = project_service.list_projects(db, name=name, page=page, page_size=page_size)
    return ApiResponse.success(data)


@router.get("/{project_id}", summary="获取项目详情")
def get_project(
    db: Annotated[Session, Depends(get_db)],
    project_id: Annotated[int, Path(gt=0, description="项目 ID")],
) -> ApiResponse[ProjectRead]:
    data = project_service.get_project(db, project_id)
    return ApiResponse.success(data)


@router.post("", summary="创建项目")
def create_project(
    project_in: ProjectCreate,
    db: Annotated[Session, Depends(get_db)],
) -> ApiResponse[ProjectRead]:
    data = project_service.create_project(db, project_in)
    return ApiResponse.success(data, message="项目创建成功")


@router.put("/{project_id}", summary="更新项目")
def update_project(
    project_in: ProjectUpdate,
    db: Annotated[Session, Depends(get_db)],
    project_id: Annotated[int, Path(gt=0, description="项目 ID")],
) -> ApiResponse[ProjectRead]:
    data = project_service.update_project(db, project_id, project_in)
    return ApiResponse.success(data, message="项目更新成功")


@router.delete("/{project_id}", summary="删除项目")
def delete_project(
    db: Annotated[Session, Depends(get_db)],
    project_id: Annotated[int, Path(gt=0, description="项目 ID")],
) -> ApiResponse[None]:
    project_service.delete_project(db, project_id)
    return ApiResponse.success(message="项目删除成功")
