from typing import Annotated

from fastapi import APIRouter, Depends, Path, Query
from sqlalchemy.orm import Session

from app.db.session import get_db
from app.schemas.extraction import ExtractionCreate, ExtractionListData, ExtractionRead, ExtractionUpdate
from app.schemas.response import ApiResponse
from app.services import extraction_service

router = APIRouter(prefix="/extractions")


@router.get("", summary="获取参数提取规则列表")
def list_extractions(
    db: Annotated[Session, Depends(get_db)],
    case_id: Annotated[int | None, Query(gt=0, description="测试用例 ID")] = None,
    page: Annotated[int, Query(ge=1)] = 1,
    page_size: Annotated[int, Query(ge=1, le=100)] = 100,
) -> ApiResponse[ExtractionListData]:
    return ApiResponse.success(extraction_service.list_extractions(db, case_id=case_id, page=page, page_size=page_size))


@router.get("/{extraction_id}", summary="获取参数提取规则详情")
def get_extraction(db: Annotated[Session, Depends(get_db)], extraction_id: Annotated[int, Path(gt=0)]) -> ApiResponse[ExtractionRead]:
    return ApiResponse.success(extraction_service.get_extraction(db, extraction_id))


@router.post("", summary="创建参数提取规则")
def create_extraction(extraction_in: ExtractionCreate, db: Annotated[Session, Depends(get_db)]) -> ApiResponse[ExtractionRead]:
    return ApiResponse.success(extraction_service.create_extraction(db, extraction_in), message="参数提取规则创建成功")


@router.put("/{extraction_id}", summary="更新参数提取规则")
def update_extraction(extraction_in: ExtractionUpdate, db: Annotated[Session, Depends(get_db)], extraction_id: Annotated[int, Path(gt=0)]) -> ApiResponse[ExtractionRead]:
    return ApiResponse.success(extraction_service.update_extraction(db, extraction_id, extraction_in), message="参数提取规则更新成功")


@router.delete("/{extraction_id}", summary="删除参数提取规则")
def delete_extraction(db: Annotated[Session, Depends(get_db)], extraction_id: Annotated[int, Path(gt=0)]) -> ApiResponse[None]:
    extraction_service.delete_extraction(db, extraction_id)
    return ApiResponse.success(message="参数提取规则删除成功")
