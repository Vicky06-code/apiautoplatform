from sqlalchemy import Select, func, select
from sqlalchemy.orm import Session

from app.models.extraction import Extraction
from app.schemas.extraction import ExtractionCreate, ExtractionUpdate


def get_by_id(db: Session, extraction_id: int) -> Extraction | None:
    return db.get(Extraction, extraction_id)


def list_extractions(
    db: Session,
    *,
    case_id: int | None = None,
    enabled_only: bool = False,
    page: int = 1,
    page_size: int = 100,
) -> tuple[list[Extraction], int]:
    stmt: Select[tuple[Extraction]] = select(Extraction)
    count_stmt = select(func.count(Extraction.id))
    if case_id is not None:
        stmt = stmt.where(Extraction.case_id == case_id)
        count_stmt = count_stmt.where(Extraction.case_id == case_id)
    if enabled_only:
        stmt = stmt.where(Extraction.enabled.is_(True))
        count_stmt = count_stmt.where(Extraction.enabled.is_(True))
    total = db.scalar(count_stmt) or 0
    items = db.scalars(stmt.order_by(Extraction.id.asc()).offset((page - 1) * page_size).limit(page_size)).all()
    return list(items), total


def create_extraction(db: Session, extraction_in: ExtractionCreate) -> Extraction:
    extraction = Extraction(**extraction_in.model_dump())
    db.add(extraction)
    db.commit()
    db.refresh(extraction)
    return extraction


def replace_case_extractions(
    db: Session,
    case_id: int,
    extractions: list[ExtractionCreate | ExtractionUpdate],
) -> None:
    db.query(Extraction).filter(Extraction.case_id == case_id).delete()
    for extraction_in in extractions:
        data = extraction_in.model_dump(exclude={"id"})
        data["case_id"] = case_id
        db.add(Extraction(**data))


def update_extraction(db: Session, extraction: Extraction, extraction_in: ExtractionUpdate) -> Extraction:
    update_data = extraction_in.model_dump(exclude_unset=True, exclude={"id"})
    for field, value in update_data.items():
        setattr(extraction, field, value)
    db.add(extraction)
    db.commit()
    db.refresh(extraction)
    return extraction


def delete_extraction(db: Session, extraction: Extraction) -> None:
    db.delete(extraction)
    db.commit()
