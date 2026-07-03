from fastapi import APIRouter

from app.schemas.response import ApiResponse

router = APIRouter()


@router.get("/reports", summary="Report list placeholder")
def list_reports() -> ApiResponse[list]:
    return ApiResponse.success([])
