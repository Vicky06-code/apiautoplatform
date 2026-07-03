from sqlalchemy.orm import Session

from app.core.exceptions import BusinessException
from app.crud import project as project_crud
from app.models.project import Project
from app.schemas.project import ProjectCreate, ProjectListData, ProjectRead, ProjectUpdate


def list_projects(
    db: Session,
    *,
    name: str | None = None,
    page: int = 1,
    page_size: int = 10,
) -> ProjectListData:
    items, total = project_crud.get_projects(db, name=name, page=page, page_size=page_size)
    return ProjectListData(
        items=[ProjectRead.model_validate(item) for item in items],
        total=total,
        page=page,
        page_size=page_size,
    )


def get_project_or_404(db: Session, project_id: int) -> Project:
    project = project_crud.get_project(db, project_id)
    if project is None:
        raise BusinessException(message=f"项目不存在: {project_id}", code=40404)
    return project


def get_project(db: Session, project_id: int) -> ProjectRead:
    return ProjectRead.model_validate(get_project_or_404(db, project_id))


def create_project(db: Session, project_in: ProjectCreate) -> ProjectRead:
    project = project_crud.create_project(db, project_in)
    return ProjectRead.model_validate(project)


def update_project(db: Session, project_id: int, project_in: ProjectUpdate) -> ProjectRead:
    project = get_project_or_404(db, project_id)
    project = project_crud.update_project(db, project, project_in)
    return ProjectRead.model_validate(project)


def delete_project(db: Session, project_id: int) -> None:
    project = get_project_or_404(db, project_id)
    project_crud.delete_project(db, project)
