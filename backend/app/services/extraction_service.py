from sqlalchemy.orm import Session

from app.core.exceptions import BusinessException
from app.repositories import extraction_repository, test_case_repository
from app.schemas.extraction import ExtractionCreate, ExtractionListData, ExtractionRead, ExtractionUpdate


def list_extractions(
    db: Session,
    *,
    case_id: int | None = None,
    page: int = 1,
    page_size: int = 100,
) -> ExtractionListData:
    if case_id is not None:
        ensure_case_exists(db, case_id)
    items, total = extraction_repository.list_extractions(db, case_id=case_id, page=page, page_size=page_size)
    return ExtractionListData(
        items=[ExtractionRead.model_validate(item) for item in items],
        total=total,
        page=page,
        page_size=page_size,
    )


def get_extraction(db: Session, extraction_id: int) -> ExtractionRead:
    return ExtractionRead.model_validate(get_extraction_or_404(db, extraction_id))


def create_extraction(db: Session, extraction_in: ExtractionCreate) -> ExtractionRead:
    if extraction_in.case_id is None:
        raise BusinessException(message="测试用例 ID 不能为空", code=40001)
    ensure_case_exists(db, extraction_in.case_id)
    return ExtractionRead.model_validate(extraction_repository.create_extraction(db, extraction_in))


def update_extraction(db: Session, extraction_id: int, extraction_in: ExtractionUpdate) -> ExtractionRead:
    extraction = get_extraction_or_404(db, extraction_id)
    case_id = extraction_in.case_id if extraction_in.case_id is not None else extraction.case_id
    ensure_case_exists(db, case_id)
    return ExtractionRead.model_validate(extraction_repository.update_extraction(db, extraction, extraction_in))


def delete_extraction(db: Session, extraction_id: int) -> None:
    extraction_repository.delete_extraction(db, get_extraction_or_404(db, extraction_id))


def ensure_case_exists(db: Session, case_id: int):
    test_case = test_case_repository.get_by_id(db, case_id)
    if test_case is None:
        raise BusinessException(message=f"测试用例不存在: {case_id}", code=40404)
    return test_case


def get_extraction_or_404(db: Session, extraction_id: int):
    extraction = extraction_repository.get_by_id(db, extraction_id)
    if extraction is None:
        raise BusinessException(message=f"参数提取规则不存在: {extraction_id}", code=40404)
    return extraction
