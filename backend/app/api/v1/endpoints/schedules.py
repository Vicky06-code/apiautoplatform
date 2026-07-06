from typing import Annotated

from fastapi import APIRouter, Depends, Path, Query
from sqlalchemy.orm import Session

from app.db.session import get_db
from app.schemas.response import ApiResponse
from app.schemas.schedule import RunPendingResult, ScheduleCreate, ScheduleListData, ScheduleRead, ScheduleUpdate
from app.services import scheduler_service

router = APIRouter(prefix="/schedules")


@router.get("", summary="Get schedule list")
def list_schedules(
    db: Annotated[Session, Depends(get_db)],
    project_id: Annotated[int | None, Query(gt=0)] = None,
    collection_id: Annotated[int | None, Query(gt=0)] = None,
    enabled: Annotated[bool | None, Query()] = None,
    page: Annotated[int, Query(ge=1)] = 1,
    page_size: Annotated[int, Query(ge=1, le=100)] = 10,
) -> ApiResponse[ScheduleListData]:
    return ApiResponse.success(
        scheduler_service.list_schedules(
            db,
            project_id=project_id,
            collection_id=collection_id,
            enabled=enabled,
            page=page,
            page_size=page_size,
        )
    )


@router.post("/run-pending", summary="Scan schedules and enqueue due collections")
def run_pending(db: Annotated[Session, Depends(get_db)]) -> ApiResponse[RunPendingResult]:
    return ApiResponse.success(scheduler_service.run_pending(db), message="Pending schedules scanned")


@router.get("/{schedule_id}", summary="Get schedule detail")
def get_schedule(
    db: Annotated[Session, Depends(get_db)],
    schedule_id: Annotated[int, Path(gt=0)],
) -> ApiResponse[ScheduleRead]:
    return ApiResponse.success(scheduler_service.get_schedule(db, schedule_id))


@router.post("", summary="Create schedule")
def create_schedule(
    schedule_in: ScheduleCreate,
    db: Annotated[Session, Depends(get_db)],
) -> ApiResponse[ScheduleRead]:
    return ApiResponse.success(scheduler_service.create_schedule(db, schedule_in), message="Schedule created")


@router.put("/{schedule_id}", summary="Update schedule")
def update_schedule(
    schedule_in: ScheduleUpdate,
    db: Annotated[Session, Depends(get_db)],
    schedule_id: Annotated[int, Path(gt=0)],
) -> ApiResponse[ScheduleRead]:
    return ApiResponse.success(scheduler_service.update_schedule(db, schedule_id, schedule_in), message="Schedule updated")


@router.delete("/{schedule_id}", summary="Delete schedule")
def delete_schedule(
    db: Annotated[Session, Depends(get_db)],
    schedule_id: Annotated[int, Path(gt=0)],
) -> ApiResponse[None]:
    scheduler_service.delete_schedule(db, schedule_id)
    return ApiResponse.success(message="Schedule deleted")
