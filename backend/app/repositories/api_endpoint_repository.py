from sqlalchemy.orm import Session

from app.models.api_endpoint import ApiEndpoint


def get_by_id(db: Session, endpoint_id: int) -> ApiEndpoint | None:
    return db.get(ApiEndpoint, endpoint_id)
