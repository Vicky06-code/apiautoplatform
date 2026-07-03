from fastapi import APIRouter

from app.schemas.response import ApiResponse

router = APIRouter()


@router.post("/login", summary="Reserved login endpoint")
def login_placeholder() -> ApiResponse[dict[str, str]]:
    return ApiResponse.success({"token_type": "bearer", "access_token": "reserved"})
