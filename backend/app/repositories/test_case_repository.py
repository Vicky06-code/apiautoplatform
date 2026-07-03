from sqlalchemy import Select, func, select
from sqlalchemy.orm import Session

from app.models.assertion import Assertion
from app.models.extraction import Extraction
from app.models.test_case import TestCase
from app.schemas.test_case import AssertionCreate, AssertionUpdate, TestCaseCreate, TestCaseUpdate


def get_by_id(db: Session, case_id: int) -> TestCase | None:
    return db.get(TestCase, case_id)


def list_assertions(db: Session, case_id: int, *, enabled_only: bool = False) -> list[Assertion]:
    stmt = select(Assertion).where(Assertion.case_id == case_id).order_by(Assertion.id.asc())
    if enabled_only:
        stmt = stmt.where(Assertion.enabled.is_(True))
    return list(db.scalars(stmt).all())


def list_extractions(db: Session, case_id: int, *, enabled_only: bool = False) -> list[Extraction]:
    stmt = select(Extraction).where(Extraction.case_id == case_id).order_by(Extraction.id.asc())
    if enabled_only:
        stmt = stmt.where(Extraction.enabled.is_(True))
    return list(db.scalars(stmt).all())


def list_cases(
    db: Session,
    *,
    project_id: int | None = None,
    endpoint_id: int | None = None,
    name: str | None = None,
    page: int = 1,
    page_size: int = 10,
) -> tuple[list[TestCase], int]:
    stmt: Select[tuple[TestCase]] = select(TestCase)
    count_stmt = select(func.count(TestCase.id))

    if project_id is not None:
        stmt = stmt.where(TestCase.project_id == project_id)
        count_stmt = count_stmt.where(TestCase.project_id == project_id)

    if endpoint_id is not None:
        stmt = stmt.where(TestCase.endpoint_id == endpoint_id)
        count_stmt = count_stmt.where(TestCase.endpoint_id == endpoint_id)

    if name:
        keyword = f"%{name.strip()}%"
        stmt = stmt.where(TestCase.name.like(keyword))
        count_stmt = count_stmt.where(TestCase.name.like(keyword))

    total = db.scalar(count_stmt) or 0
    items = db.scalars(
        stmt.order_by(TestCase.created_at.desc())
        .offset((page - 1) * page_size)
        .limit(page_size)
    ).all()
    return list(items), total


def create_case(db: Session, case_in: TestCaseCreate) -> TestCase:
    case_data = case_in.model_dump(exclude={"assertions", "extractions"})
    test_case = TestCase(**case_data)
    db.add(test_case)
    db.flush()

    for assertion_in in case_in.assertions:
        db.add(_build_assertion(test_case.id, assertion_in))
    for extraction_in in case_in.extractions:
        data = extraction_in.model_dump(exclude={"id"})
        data["case_id"] = test_case.id
        db.add(Extraction(**data))

    db.commit()
    db.refresh(test_case)
    return test_case


def update_case(db: Session, test_case: TestCase, case_in: TestCaseUpdate) -> TestCase:
    update_data = case_in.model_dump(exclude_unset=True, exclude={"assertions", "extractions"})
    for required_field in ("project_id", "endpoint_id", "name"):
        if update_data.get(required_field) is None:
            update_data.pop(required_field, None)

    for field, value in update_data.items():
        setattr(test_case, field, value)

    if case_in.assertions is not None:
        db.query(Assertion).filter(Assertion.case_id == test_case.id).delete()
        for assertion_in in case_in.assertions:
            db.add(_build_assertion(test_case.id, assertion_in))
    if case_in.extractions is not None:
        db.query(Extraction).filter(Extraction.case_id == test_case.id).delete()
        for extraction_in in case_in.extractions:
            data = extraction_in.model_dump(exclude={"id"})
            data["case_id"] = test_case.id
            db.add(Extraction(**data))

    db.add(test_case)
    db.commit()
    db.refresh(test_case)
    return test_case


def delete_case(db: Session, test_case: TestCase) -> None:
    db.query(Assertion).filter(Assertion.case_id == test_case.id).delete()
    db.query(Extraction).filter(Extraction.case_id == test_case.id).delete()
    db.delete(test_case)
    db.commit()


def _build_assertion(case_id: int, assertion_in: AssertionCreate | AssertionUpdate) -> Assertion:
    data = assertion_in.model_dump(exclude={"id"})
    return Assertion(case_id=case_id, **data)
