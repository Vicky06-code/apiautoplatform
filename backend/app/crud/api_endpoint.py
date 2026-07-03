from sqlalchemy import Select, func, select
from sqlalchemy.orm import Session

from app.models.api_endpoint import ApiEndpoint
from app.schemas.api_endpoint import ApiEndpointCreate, ApiEndpointUpdate


def get_endpoint(db: Session, endpoint_id: int) -> ApiEndpoint | None:
    return db.get(ApiEndpoint, endpoint_id)


def get_endpoints(
    db: Session,
    *,
    project_id: int | None = None,
    name: str | None = None,
    method: str | None = None,
    module: str | None = None,
    page: int = 1,
    page_size: int = 10,
) -> tuple[list[ApiEndpoint], int]:
    stmt: Select[tuple[ApiEndpoint]] = select(ApiEndpoint)
    count_stmt = select(func.count(ApiEndpoint.id))

    if project_id is not None:
        stmt = stmt.where(ApiEndpoint.project_id == project_id)
        count_stmt = count_stmt.where(ApiEndpoint.project_id == project_id)

    if name:
        keyword = f"%{name.strip()}%"
        stmt = stmt.where(ApiEndpoint.name.like(keyword))
        count_stmt = count_stmt.where(ApiEndpoint.name.like(keyword))

    if method:
        normalized_method = method.upper()
        stmt = stmt.where(ApiEndpoint.method == normalized_method)
        count_stmt = count_stmt.where(ApiEndpoint.method == normalized_method)

    if module:
        module_keyword = f"%{module.strip()}%"
        stmt = stmt.where(ApiEndpoint.module.like(module_keyword))
        count_stmt = count_stmt.where(ApiEndpoint.module.like(module_keyword))

    total = db.scalar(count_stmt) or 0
    items = db.scalars(
        stmt.order_by(ApiEndpoint.created_at.desc())
        .offset((page - 1) * page_size)
        .limit(page_size)
    ).all()
    return list(items), total


def create_endpoint(db: Session, endpoint_in: ApiEndpointCreate) -> ApiEndpoint:
    endpoint = ApiEndpoint(**endpoint_in.model_dump())
    db.add(endpoint)
    db.commit()
    db.refresh(endpoint)
    return endpoint


def update_endpoint(db: Session, endpoint: ApiEndpoint, endpoint_in: ApiEndpointUpdate) -> ApiEndpoint:
    update_data = endpoint_in.model_dump(exclude_unset=True)
    for required_field in ("project_id", "name", "method", "path", "content_type", "status"):
        if update_data.get(required_field) is None:
            update_data.pop(required_field, None)

    for field, value in update_data.items():
        setattr(endpoint, field, value)
    db.add(endpoint)
    db.commit()
    db.refresh(endpoint)
    return endpoint


def delete_endpoint(db: Session, endpoint: ApiEndpoint) -> None:
    db.delete(endpoint)
    db.commit()
