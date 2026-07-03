from sqlalchemy import Select, func, select
from sqlalchemy.orm import Session

from app.models.environment import Environment
from app.models.environment_variable import EnvironmentVariable
from app.schemas.environment import (
    EnvironmentCreate,
    EnvironmentUpdate,
    EnvironmentVariableCreate,
    EnvironmentVariableUpdate,
)


def get_environment(db: Session, environment_id: int) -> Environment | None:
    return db.get(Environment, environment_id)


def get_default_environment(db: Session, project_id: int) -> Environment | None:
    return db.scalars(
        select(Environment)
        .where(Environment.project_id == project_id, Environment.enabled.is_(True))
        .order_by(Environment.id.asc())
        .limit(1)
    ).first()


def list_environments(
    db: Session,
    *,
    project_id: int | None = None,
    name: str | None = None,
    page: int = 1,
    page_size: int = 10,
) -> tuple[list[Environment], int]:
    stmt: Select[tuple[Environment]] = select(Environment)
    count_stmt = select(func.count(Environment.id))
    if project_id is not None:
        stmt = stmt.where(Environment.project_id == project_id)
        count_stmt = count_stmt.where(Environment.project_id == project_id)
    if name:
        keyword = f"%{name.strip()}%"
        stmt = stmt.where(Environment.name.like(keyword))
        count_stmt = count_stmt.where(Environment.name.like(keyword))
    total = db.scalar(count_stmt) or 0
    items = db.scalars(stmt.order_by(Environment.created_at.desc()).offset((page - 1) * page_size).limit(page_size)).all()
    return list(items), total


def create_environment(db: Session, environment_in: EnvironmentCreate) -> Environment:
    environment = Environment(**environment_in.model_dump())
    db.add(environment)
    db.commit()
    db.refresh(environment)
    return environment


def update_environment(db: Session, environment: Environment, environment_in: EnvironmentUpdate) -> Environment:
    update_data = environment_in.model_dump(exclude_unset=True)
    for field, value in update_data.items():
        setattr(environment, field, value)
    db.add(environment)
    db.commit()
    db.refresh(environment)
    return environment


def delete_environment(db: Session, environment: Environment) -> None:
    db.delete(environment)
    db.commit()


def get_variable(db: Session, variable_id: int) -> EnvironmentVariable | None:
    return db.get(EnvironmentVariable, variable_id)


def get_variable_by_key(db: Session, environment_id: int, key: str) -> EnvironmentVariable | None:
    return db.scalars(
        select(EnvironmentVariable).where(
            EnvironmentVariable.environment_id == environment_id,
            EnvironmentVariable.key == key,
        )
    ).first()


def list_variables(
    db: Session,
    *,
    environment_id: int | None = None,
    key: str | None = None,
    enabled_only: bool = False,
    page: int = 1,
    page_size: int = 100,
) -> tuple[list[EnvironmentVariable], int]:
    stmt: Select[tuple[EnvironmentVariable]] = select(EnvironmentVariable)
    count_stmt = select(func.count(EnvironmentVariable.id))
    if environment_id is not None:
        stmt = stmt.where(EnvironmentVariable.environment_id == environment_id)
        count_stmt = count_stmt.where(EnvironmentVariable.environment_id == environment_id)
    if key:
        keyword = f"%{key.strip()}%"
        stmt = stmt.where(EnvironmentVariable.key.like(keyword))
        count_stmt = count_stmt.where(EnvironmentVariable.key.like(keyword))
    if enabled_only:
        stmt = stmt.where(EnvironmentVariable.enabled.is_(True))
        count_stmt = count_stmt.where(EnvironmentVariable.enabled.is_(True))
    total = db.scalar(count_stmt) or 0
    items = db.scalars(
        stmt.order_by(EnvironmentVariable.created_at.desc()).offset((page - 1) * page_size).limit(page_size)
    ).all()
    return list(items), total


def create_variable(db: Session, variable_in: EnvironmentVariableCreate) -> EnvironmentVariable:
    variable = EnvironmentVariable(**variable_in.model_dump())
    db.add(variable)
    db.commit()
    db.refresh(variable)
    return variable


def upsert_variable(db: Session, environment_id: int, key: str, value: str | None) -> EnvironmentVariable:
    variable = get_variable_by_key(db, environment_id, key)
    if variable is None:
        variable = EnvironmentVariable(environment_id=environment_id, key=key, value=value, enabled=True)
    else:
        variable.value = value
    db.add(variable)
    db.commit()
    db.refresh(variable)
    return variable


def update_variable(
    db: Session,
    variable: EnvironmentVariable,
    variable_in: EnvironmentVariableUpdate,
) -> EnvironmentVariable:
    update_data = variable_in.model_dump(exclude_unset=True)
    for field, value in update_data.items():
        setattr(variable, field, value)
    db.add(variable)
    db.commit()
    db.refresh(variable)
    return variable


def delete_variable(db: Session, variable: EnvironmentVariable) -> None:
    db.delete(variable)
    db.commit()
