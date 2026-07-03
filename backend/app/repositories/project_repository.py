from sqlalchemy.orm import Session

from app.models.project import Project


def get_by_id(db: Session, project_id: int) -> Project | None:
    return db.get(Project, project_id)
