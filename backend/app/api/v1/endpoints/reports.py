from datetime import datetime
from typing import Annotated

from fastapi import APIRouter, Depends, Path, Query
from sqlalchemy.orm import Session

from app.db.session import get_db
from app.schemas.report import ReportListData, ReportRead
from app.schemas.response import ApiResponse
from app.services import report_service

router = APIRouter(prefix="/reports")


@router.get("", summary="Get test report list")
def list_reports(
    db: Annotated[Session, Depends(get_db)],
    project_id: Annotated[int | None, Query(gt=0, description="Project ID")] = None,
    collection_id: Annotated[int | None, Query(gt=0, description="Collection ID")] = None,
    status: Annotated[str | None, Query(description="Execution status")] = None,
    started_at: Annotated[datetime | None, Query(description="Created after")] = None,
    finished_at: Annotated[datetime | None, Query(description="Created before")] = None,
    page: Annotated[int, Query(ge=1)] = 1,
    page_size: Annotated[int, Query(ge=1, le=100)] = 10,
) -> ApiResponse[ReportListData]:
    return ApiResponse.success(
        report_service.list_reports(
            db,
            project_id=project_id,
            collection_id=collection_id,
            status=status,
            started_at=started_at,
            finished_at=finished_at,
            page=page,
            page_size=page_size,
        )
    )


@router.get("/{report_id}", summary="Get test report detail")
def get_report(
    db: Annotated[Session, Depends(get_db)],
    report_id: Annotated[int, Path(gt=0, description="Report ID")],
) -> ApiResponse[ReportRead]:
    return ApiResponse.success(report_service.get_report(db, report_id))


@router.delete("/{report_id}", summary="Delete test report")
def delete_report(
    db: Annotated[Session, Depends(get_db)],
    report_id: Annotated[int, Path(gt=0, description="Report ID")],
) -> ApiResponse[None]:
    report_service.delete_report(db, report_id)
    return ApiResponse.success(message="Report deleted")
