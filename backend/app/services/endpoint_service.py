from sqlalchemy.orm import Session

from app.core.exceptions import BusinessException
from app.crud import api_endpoint as endpoint_crud
from app.crud import project as project_crud
from app.models.api_endpoint import ApiEndpoint
from app.schemas.api_endpoint import (
    ApiEndpointCreate,
    ApiEndpointListData,
    ApiEndpointRead,
    ApiEndpointUpdate,
)


def ensure_project_exists(db: Session, project_id: int) -> None:
    if project_crud.get_project(db, project_id) is None:
        raise BusinessException(message=f"项目不存在: {project_id}", code=40404)


def list_endpoints(
    db: Session,
    *,
    project_id: int | None = None,
    name: str | None = None,
    method: str | None = None,
    module: str | None = None,
    page: int = 1,
    page_size: int = 10,
) -> ApiEndpointListData:
    if project_id is not None:
        ensure_project_exists(db, project_id)

    items, total = endpoint_crud.get_endpoints(
        db,
        project_id=project_id,
        name=name,
        method=method,
        module=module,
        page=page,
        page_size=page_size,
    )
    return ApiEndpointListData(
        items=[ApiEndpointRead.model_validate(item) for item in items],
        total=total,
        page=page,
        page_size=page_size,
    )


def get_endpoint_or_404(db: Session, endpoint_id: int) -> ApiEndpoint:
    endpoint = endpoint_crud.get_endpoint(db, endpoint_id)
    if endpoint is None:
        raise BusinessException(message=f"接口不存在: {endpoint_id}", code=40404)
    return endpoint


def get_endpoint(db: Session, endpoint_id: int) -> ApiEndpointRead:
    return ApiEndpointRead.model_validate(get_endpoint_or_404(db, endpoint_id))


def create_endpoint(db: Session, endpoint_in: ApiEndpointCreate) -> ApiEndpointRead:
    ensure_project_exists(db, endpoint_in.project_id)
    endpoint = endpoint_crud.create_endpoint(db, endpoint_in)
    return ApiEndpointRead.model_validate(endpoint)


def update_endpoint(db: Session, endpoint_id: int, endpoint_in: ApiEndpointUpdate) -> ApiEndpointRead:
    endpoint = get_endpoint_or_404(db, endpoint_id)
    if endpoint_in.project_id is not None:
        ensure_project_exists(db, endpoint_in.project_id)
    endpoint = endpoint_crud.update_endpoint(db, endpoint, endpoint_in)
    return ApiEndpointRead.model_validate(endpoint)


def delete_endpoint(db: Session, endpoint_id: int) -> None:
    endpoint = get_endpoint_or_404(db, endpoint_id)
    endpoint_crud.delete_endpoint(db, endpoint)
