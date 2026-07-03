from fastapi import APIRouter

from app.schemas.response import ApiResponse

router = APIRouter()


@router.get("/health", summary="Health check")
def health_check() -> ApiResponse[dict[str, str]]:
    return ApiResponse.success({"status": "ok"})
