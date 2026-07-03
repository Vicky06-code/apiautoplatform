from typing import Annotated

from fastapi import APIRouter, Depends, Path, Query
from sqlalchemy.orm import Session

from app.db.session import get_db
from app.schemas.collection import (
    CollectionCreate,
    CollectionListData,
    CollectionRead,
    CollectionResult,
    CollectionUpdate,
    ExecutionConfig,
)
from app.schemas.response import ApiResponse
from app.services import collection_service

router = APIRouter(prefix="/collections")


@router.get("", summary="获取测试集合列表")
def list_collections(
    db: Annotated[Session, Depends(get_db)],
    project_id: Annotated[int | None, Query(gt=0, description="项目 ID")] = None,
    name: Annotated[str | None, Query(description="集合名称")] = None,
    page: Annotated[int, Query(ge=1)] = 1,
    page_size: Annotated[int, Query(ge=1, le=100)] = 10,
) -> ApiResponse[CollectionListData]:
    return ApiResponse.success(
        collection_service.list_collections(db, project_id=project_id, name=name, page=page, page_size=page_size)
    )


@router.get("/{collection_id}", summary="获取测试集合详情")
def get_collection(
    db: Annotated[Session, Depends(get_db)],
    collection_id: Annotated[int, Path(gt=0, description="集合 ID")],
) -> ApiResponse[CollectionRead]:
    return ApiResponse.success(collection_service.get_collection(db, collection_id))


@router.post("", summary="创建测试集合")
def create_collection(
    collection_in: CollectionCreate,
    db: Annotated[Session, Depends(get_db)],
) -> ApiResponse[CollectionRead]:
    return ApiResponse.success(collection_service.create_collection(db, collection_in), message="测试集合创建成功")


@router.put("/{collection_id}", summary="更新测试集合")
def update_collection(
    collection_in: CollectionUpdate,
    db: Annotated[Session, Depends(get_db)],
    collection_id: Annotated[int, Path(gt=0, description="集合 ID")],
) -> ApiResponse[CollectionRead]:
    return ApiResponse.success(
        collection_service.update_collection(db, collection_id, collection_in),
        message="测试集合更新成功",
    )


@router.delete("/{collection_id}", summary="删除测试集合")
def delete_collection(
    db: Annotated[Session, Depends(get_db)],
    collection_id: Annotated[int, Path(gt=0, description="集合 ID")],
) -> ApiResponse[None]:
    collection_service.delete_collection(db, collection_id)
    return ApiResponse.success(message="测试集合删除成功")


@router.post("/{collection_id}/run", summary="执行测试集合")
async def run_collection(
    db: Annotated[Session, Depends(get_db)],
    collection_id: Annotated[int, Path(gt=0, description="集合 ID")],
    environment_id: Annotated[int | None, Query(gt=0, description="执行环境 ID")] = None,
    continue_on_failure: Annotated[bool, Query(description="失败后是否继续执行")] = False,
) -> ApiResponse[CollectionResult]:
    data = await collection_service.run_collection(
        db,
        collection_id,
        environment_id=environment_id,
        config=ExecutionConfig(continue_on_failure=continue_on_failure),
    )
    return ApiResponse.success(data, message="测试集合执行完成")
