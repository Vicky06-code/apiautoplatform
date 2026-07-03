from sqlalchemy import Select, func, select
from sqlalchemy.orm import Session

from app.models.project import Project
from app.schemas.project import ProjectCreate, ProjectUpdate


def get_project(db: Session, project_id: int) -> Project | None:
    return db.get(Project, project_id)


def get_projects(
    db: Session,
    *,
    name: str | None = None,
    page: int = 1,
    page_size: int = 10,
) -> tuple[list[Project], int]:
    stmt: Select[tuple[Project]] = select(Project)
    count_stmt = select(func.count(Project.id))

    if name:
        keyword = f"%{name.strip()}%"
        stmt = stmt.where(Project.name.like(keyword))
        count_stmt = count_stmt.where(Project.name.like(keyword))

    total = db.scalar(count_stmt) or 0
    items = db.scalars(
        stmt.order_by(Project.created_at.desc())
        .offset((page - 1) * page_size)
        .limit(page_size)
    ).all()
    return list(items), total


def create_project(db: Session, project_in: ProjectCreate) -> Project:
    project = Project(**project_in.model_dump())
    db.add(project)
    db.commit()
    db.refresh(project)
    return project


def update_project(db: Session, project: Project, project_in: ProjectUpdate) -> Project:
    update_data = project_in.model_dump(exclude_unset=True)
    for required_field in ("name", "status"):
        if update_data.get(required_field) is None:
            update_data.pop(required_field, None)

    for field, value in update_data.items():
        setattr(project, field, value)
    db.add(project)
    db.commit()
    db.refresh(project)
    return project


def delete_project(db: Session, project: Project) -> None:
    db.delete(project)
    db.commit()
