from typing import Annotated

from fastapi import APIRouter, Depends
from sqlalchemy.orm import Session

from app.db.session import get_db
from app.schemas.dashboard import DashboardSummary
from app.schemas.response import ApiResponse
from app.services import dashboard_service

router = APIRouter(prefix="/dashboard")


@router.get("/summary", summary="Get dashboard summary")
def get_dashboard_summary(db: Annotated[Session, Depends(get_db)]) -> ApiResponse[DashboardSummary]:
    return ApiResponse.success(dashboard_service.get_summary(db))
