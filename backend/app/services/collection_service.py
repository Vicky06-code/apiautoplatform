from sqlalchemy.orm import Session

from app.core.exceptions import BusinessException
from app.repositories import collection_repository, project_repository, test_case_repository
from app.schemas.collection import (
    CollectionCaseRead,
    CollectionCreate,
    CollectionListData,
    CollectionRead,
    CollectionResult,
    CollectionUpdate,
    ExecutionConfig,
)
from app.services.execution import ExecutionEngine
from app.services import report_service


def list_collections(
    db: Session,
    *,
    project_id: int | None = None,
    name: str | None = None,
    page: int = 1,
    page_size: int = 10,
) -> CollectionListData:
    if project_id is not None:
        ensure_project_exists(db, project_id)
    items, total = collection_repository.list_collections(
        db,
        project_id=project_id,
        name=name,
        page=page,
        page_size=page_size,
    )
    return CollectionListData(
        items=[_build_collection_read(db, item.id) for item in items],
        total=total,
        page=page,
        page_size=page_size,
    )


def get_collection(db: Session, collection_id: int) -> CollectionRead:
    return _build_collection_read(db, get_collection_or_404(db, collection_id).id)


def create_collection(db: Session, collection_in: CollectionCreate) -> CollectionRead:
    ensure_project_exists(db, collection_in.project_id)
    validate_cases(db, collection_in.project_id, [item.case_id for item in collection_in.cases])
    collection = collection_repository.create_collection(db, collection_in)
    return _build_collection_read(db, collection.id)


def update_collection(db: Session, collection_id: int, collection_in: CollectionUpdate) -> CollectionRead:
    collection = get_collection_or_404(db, collection_id)
    project_id = collection_in.project_id if collection_in.project_id is not None else collection.project_id
    ensure_project_exists(db, project_id)
    if collection_in.cases is not None:
        validate_cases(db, project_id, [item.case_id for item in collection_in.cases])
    collection = collection_repository.update_collection(db, collection, collection_in)
    return _build_collection_read(db, collection.id)


def delete_collection(db: Session, collection_id: int) -> None:
    collection_repository.delete_collection(db, get_collection_or_404(db, collection_id))


async def run_collection(
    db: Session,
    collection_id: int,
    *,
    environment_id: int | None = None,
    config: ExecutionConfig | None = None,
) -> CollectionResult:
    result = await ExecutionEngine(db).run_collection(collection_id, environment_id=environment_id, config=config)
    result.report_id = report_service.save_collection_result(
        db,
        collection_id=collection_id,
        environment_id=environment_id,
        result=result,
    )
    return result


def get_collection_or_404(db: Session, collection_id: int):
    collection = collection_repository.get_by_id(db, collection_id)
    if collection is None:
        raise BusinessException(message=f"测试集合不存在: {collection_id}", code=40404)
    return collection


def ensure_project_exists(db: Session, project_id: int):
    project = project_repository.get_by_id(db, project_id)
    if project is None:
        raise BusinessException(message=f"项目不存在: {project_id}", code=40404)
    return project


def validate_cases(db: Session, project_id: int, case_ids: list[int]) -> None:
    for case_id in case_ids:
        test_case = test_case_repository.get_by_id(db, case_id)
        if test_case is None:
            raise BusinessException(message=f"测试用例不存在: {case_id}", code=40404)
        if test_case.project_id != project_id:
            raise BusinessException(message=f"测试用例不属于当前项目: {case_id}", code=40001)


def _build_collection_read(db: Session, collection_id: int) -> CollectionRead:
    collection = get_collection_or_404(db, collection_id)
    data = CollectionRead.model_validate(collection)
    data.cases = [
        CollectionCaseRead.model_validate(item)
        for item in collection_repository.list_cases(db, collection_id)
    ]
    return data
