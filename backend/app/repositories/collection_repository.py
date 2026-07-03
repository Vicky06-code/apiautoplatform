from sqlalchemy import Select, func, select
from sqlalchemy.orm import Session

from app.models.collection import Collection
from app.models.collection_case import CollectionCase
from app.schemas.collection import CollectionCreate, CollectionUpdate


def get_by_id(db: Session, collection_id: int) -> Collection | None:
    return db.get(Collection, collection_id)


def list_cases(db: Session, collection_id: int, *, enabled_only: bool = False) -> list[CollectionCase]:
    stmt = select(CollectionCase).where(CollectionCase.collection_id == collection_id).order_by(CollectionCase.execution_order.asc())
    if enabled_only:
        stmt = stmt.where(CollectionCase.enabled.is_(True))
    return list(db.scalars(stmt).all())


def list_collections(
    db: Session,
    *,
    project_id: int | None = None,
    name: str | None = None,
    page: int = 1,
    page_size: int = 10,
) -> tuple[list[Collection], int]:
    stmt: Select[tuple[Collection]] = select(Collection)
    count_stmt = select(func.count(Collection.id))
    if project_id is not None:
        stmt = stmt.where(Collection.project_id == project_id)
        count_stmt = count_stmt.where(Collection.project_id == project_id)
    if name:
        keyword = f"%{name.strip()}%"
        stmt = stmt.where(Collection.name.like(keyword))
        count_stmt = count_stmt.where(Collection.name.like(keyword))
    total = db.scalar(count_stmt) or 0
    items = db.scalars(stmt.order_by(Collection.created_at.desc()).offset((page - 1) * page_size).limit(page_size)).all()
    return list(items), total


def create_collection(db: Session, collection_in: CollectionCreate) -> Collection:
    collection = Collection(**collection_in.model_dump(exclude={"cases"}))
    db.add(collection)
    db.flush()
    _replace_cases(db, collection.id, collection_in.cases)
    db.commit()
    db.refresh(collection)
    return collection


def update_collection(db: Session, collection: Collection, collection_in: CollectionUpdate) -> Collection:
    update_data = collection_in.model_dump(exclude_unset=True, exclude={"cases"})
    for field, value in update_data.items():
        setattr(collection, field, value)
    if collection_in.cases is not None:
        db.query(CollectionCase).filter(CollectionCase.collection_id == collection.id).delete()
        _replace_cases(db, collection.id, collection_in.cases)
    db.add(collection)
    db.commit()
    db.refresh(collection)
    return collection


def delete_collection(db: Session, collection: Collection) -> None:
    db.query(CollectionCase).filter(CollectionCase.collection_id == collection.id).delete()
    db.delete(collection)
    db.commit()


def _replace_cases(db: Session, collection_id: int, cases) -> None:
    for index, case_in in enumerate(cases, start=1):
        data = case_in.model_dump()
        data["collection_id"] = collection_id
        data["execution_order"] = data.get("execution_order") or index
        db.add(CollectionCase(**data))
