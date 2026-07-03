from typing import Annotated, Literal

from fastapi import APIRouter, Depends, Path, Query
from sqlalchemy.orm import Session

from app.db.session import get_db
from app.schemas.api_endpoint import (
    ApiEndpointCreate,
    ApiEndpointListData,
    ApiEndpointRead,
    ApiEndpointUpdate,
)
from app.schemas.response import ApiResponse
from app.services import endpoint_service

router = APIRouter(prefix="/endpoints")


@router.get("", summary="获取接口列表")
def list_endpoints(
    db: Annotated[Session, Depends(get_db)],
    project_id: Annotated[int | None, Query(gt=0, description="所属项目 ID")] = None,
    name: Annotated[str | None, Query(description="接口名称模糊搜索")] = None,
    method: Annotated[
        Literal["GET", "POST", "PUT", "DELETE", "PATCH"] | None,
        Query(description="请求方法"),
    ] = None,
    module: Annotated[str | None, Query(description="模块名称模糊搜索")] = None,
    page: Annotated[int, Query(ge=1, description="页码")] = 1,
    page_size: Annotated[int, Query(ge=1, le=100, description="每页数量")] = 10,
) -> ApiResponse[ApiEndpointListData]:
    data = endpoint_service.list_endpoints(
        db,
        project_id=project_id,
        name=name,
        method=method,
        module=module,
        page=page,
        page_size=page_size,
    )
    return ApiResponse.success(data)


@router.get("/{endpoint_id}", summary="获取接口详情")
def get_endpoint(
    db: Annotated[Session, Depends(get_db)],
    endpoint_id: Annotated[int, Path(gt=0, description="接口 ID")],
) -> ApiResponse[ApiEndpointRead]:
    data = endpoint_service.get_endpoint(db, endpoint_id)
    return ApiResponse.success(data)


@router.post("", summary="创建接口")
def create_endpoint(
    endpoint_in: ApiEndpointCreate,
    db: Annotated[Session, Depends(get_db)],
) -> ApiResponse[ApiEndpointRead]:
    data = endpoint_service.create_endpoint(db, endpoint_in)
    return ApiResponse.success(data, message="接口创建成功")


@router.put("/{endpoint_id}", summary="更新接口")
def update_endpoint(
    endpoint_in: ApiEndpointUpdate,
    db: Annotated[Session, Depends(get_db)],
    endpoint_id: Annotated[int, Path(gt=0, description="接口 ID")],
) -> ApiResponse[ApiEndpointRead]:
    data = endpoint_service.update_endpoint(db, endpoint_id, endpoint_in)
    return ApiResponse.success(data, message="接口更新成功")


@router.delete("/{endpoint_id}", summary="删除接口")
def delete_endpoint(
    db: Annotated[Session, Depends(get_db)],
    endpoint_id: Annotated[int, Path(gt=0, description="接口 ID")],
) -> ApiResponse[None]:
    endpoint_service.delete_endpoint(db, endpoint_id)
    return ApiResponse.success(message="接口删除成功")
