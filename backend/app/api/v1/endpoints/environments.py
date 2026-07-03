from typing import Annotated

from fastapi import APIRouter, Depends, Path, Query
from sqlalchemy.orm import Session

from app.db.session import get_db
from app.schemas.environment import (
    EnvironmentCreate,
    EnvironmentListData,
    EnvironmentRead,
    EnvironmentUpdate,
    EnvironmentVariableCreate,
    EnvironmentVariableListData,
    EnvironmentVariableRead,
    EnvironmentVariableUpdate,
)
from app.schemas.response import ApiResponse
from app.services import environment_service

router = APIRouter()


@router.get("/environments", summary="获取环境列表")
def list_environments(
    db: Annotated[Session, Depends(get_db)],
    project_id: Annotated[int | None, Query(gt=0, description="项目 ID")] = None,
    name: Annotated[str | None, Query(description="环境名称")] = None,
    page: Annotated[int, Query(ge=1)] = 1,
    page_size: Annotated[int, Query(ge=1, le=100)] = 10,
) -> ApiResponse[EnvironmentListData]:
    return ApiResponse.success(environment_service.list_environments(db, project_id=project_id, name=name, page=page, page_size=page_size))


@router.get("/environments/{environment_id}", summary="获取环境详情")
def get_environment(db: Annotated[Session, Depends(get_db)], environment_id: Annotated[int, Path(gt=0)]) -> ApiResponse[EnvironmentRead]:
    return ApiResponse.success(environment_service.get_environment(db, environment_id))


@router.post("/environments", summary="创建环境")
def create_environment(environment_in: EnvironmentCreate, db: Annotated[Session, Depends(get_db)]) -> ApiResponse[EnvironmentRead]:
    return ApiResponse.success(environment_service.create_environment(db, environment_in), message="环境创建成功")


@router.put("/environments/{environment_id}", summary="更新环境")
def update_environment(environment_in: EnvironmentUpdate, db: Annotated[Session, Depends(get_db)], environment_id: Annotated[int, Path(gt=0)]) -> ApiResponse[EnvironmentRead]:
    return ApiResponse.success(environment_service.update_environment(db, environment_id, environment_in), message="环境更新成功")


@router.delete("/environments/{environment_id}", summary="删除环境")
def delete_environment(db: Annotated[Session, Depends(get_db)], environment_id: Annotated[int, Path(gt=0)]) -> ApiResponse[None]:
    environment_service.delete_environment(db, environment_id)
    return ApiResponse.success(message="环境删除成功")


@router.get("/environment-variables", summary="获取环境变量列表")
def list_variables(
    db: Annotated[Session, Depends(get_db)],
    environment_id: Annotated[int | None, Query(gt=0, description="环境 ID")] = None,
    key: Annotated[str | None, Query(description="变量 Key")] = None,
    page: Annotated[int, Query(ge=1)] = 1,
    page_size: Annotated[int, Query(ge=1, le=1000)] = 100,
) -> ApiResponse[EnvironmentVariableListData]:
    return ApiResponse.success(environment_service.list_variables(db, environment_id=environment_id, key=key, page=page, page_size=page_size))


@router.post("/environment-variables", summary="创建环境变量")
def create_variable(variable_in: EnvironmentVariableCreate, db: Annotated[Session, Depends(get_db)]) -> ApiResponse[EnvironmentVariableRead]:
    return ApiResponse.success(environment_service.create_variable(db, variable_in), message="环境变量创建成功")


@router.put("/environment-variables/{variable_id}", summary="更新环境变量")
def update_variable(variable_in: EnvironmentVariableUpdate, db: Annotated[Session, Depends(get_db)], variable_id: Annotated[int, Path(gt=0)]) -> ApiResponse[EnvironmentVariableRead]:
    return ApiResponse.success(environment_service.update_variable(db, variable_id, variable_in), message="环境变量更新成功")


@router.delete("/environment-variables/{variable_id}", summary="删除环境变量")
def delete_variable(db: Annotated[Session, Depends(get_db)], variable_id: Annotated[int, Path(gt=0)]) -> ApiResponse[None]:
    environment_service.delete_variable(db, variable_id)
    return ApiResponse.success(message="环境变量删除成功")
