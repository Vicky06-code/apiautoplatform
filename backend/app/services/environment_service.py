from sqlalchemy.orm import Session

from app.core.exceptions import BusinessException
from app.repositories import environment_repository, project_repository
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


def list_environments(
    db: Session,
    *,
    project_id: int | None = None,
    name: str | None = None,
    page: int = 1,
    page_size: int = 10,
) -> EnvironmentListData:
    if project_id is not None:
        ensure_project_exists(db, project_id)
    items, total = environment_repository.list_environments(
        db, project_id=project_id, name=name, page=page, page_size=page_size
    )
    return EnvironmentListData(
        items=[EnvironmentRead.model_validate(item) for item in items],
        total=total,
        page=page,
        page_size=page_size,
    )


def get_environment(db: Session, environment_id: int) -> EnvironmentRead:
    return EnvironmentRead.model_validate(get_environment_or_404(db, environment_id))


def create_environment(db: Session, environment_in: EnvironmentCreate) -> EnvironmentRead:
    ensure_project_exists(db, environment_in.project_id)
    return EnvironmentRead.model_validate(environment_repository.create_environment(db, environment_in))


def update_environment(db: Session, environment_id: int, environment_in: EnvironmentUpdate) -> EnvironmentRead:
    environment = get_environment_or_404(db, environment_id)
    project_id = environment_in.project_id if environment_in.project_id is not None else environment.project_id
    ensure_project_exists(db, project_id)
    return EnvironmentRead.model_validate(environment_repository.update_environment(db, environment, environment_in))


def delete_environment(db: Session, environment_id: int) -> None:
    environment_repository.delete_environment(db, get_environment_or_404(db, environment_id))


def list_variables(
    db: Session,
    *,
    environment_id: int | None = None,
    key: str | None = None,
    page: int = 1,
    page_size: int = 100,
) -> EnvironmentVariableListData:
    if environment_id is not None:
        get_environment_or_404(db, environment_id)
    items, total = environment_repository.list_variables(
        db, environment_id=environment_id, key=key, page=page, page_size=page_size
    )
    return EnvironmentVariableListData(
        items=[EnvironmentVariableRead.model_validate(item) for item in items],
        total=total,
        page=page,
        page_size=page_size,
    )


def get_variable(db: Session, variable_id: int) -> EnvironmentVariableRead:
    return EnvironmentVariableRead.model_validate(get_variable_or_404(db, variable_id))


def create_variable(db: Session, variable_in: EnvironmentVariableCreate) -> EnvironmentVariableRead:
    get_environment_or_404(db, variable_in.environment_id)
    return EnvironmentVariableRead.model_validate(environment_repository.create_variable(db, variable_in))


def update_variable(db: Session, variable_id: int, variable_in: EnvironmentVariableUpdate) -> EnvironmentVariableRead:
    variable = get_variable_or_404(db, variable_id)
    environment_id = variable_in.environment_id if variable_in.environment_id is not None else variable.environment_id
    get_environment_or_404(db, environment_id)
    return EnvironmentVariableRead.model_validate(environment_repository.update_variable(db, variable, variable_in))


def delete_variable(db: Session, variable_id: int) -> None:
    environment_repository.delete_variable(db, get_variable_or_404(db, variable_id))


def get_environment_or_404(db: Session, environment_id: int):
    environment = environment_repository.get_environment(db, environment_id)
    if environment is None:
        raise BusinessException(message=f"环境不存在: {environment_id}", code=40404)
    return environment


def get_variable_or_404(db: Session, variable_id: int):
    variable = environment_repository.get_variable(db, variable_id)
    if variable is None:
        raise BusinessException(message=f"环境变量不存在: {variable_id}", code=40404)
    return variable


def ensure_project_exists(db: Session, project_id: int):
    project = project_repository.get_by_id(db, project_id)
    if project is None:
        raise BusinessException(message=f"项目不存在: {project_id}", code=40404)
    return project
