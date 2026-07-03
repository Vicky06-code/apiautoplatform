from fastapi import APIRouter

from app.schemas.response import ApiResponse

router = APIRouter()


@router.get("/projects", summary="Project list placeholder")
def list_projects() -> ApiResponse[list]:
    return ApiResponse.success([])


@router.get("/api-endpoints", summary="API endpoint list placeholder")
def list_api_endpoints() -> ApiResponse[list]:
    return ApiResponse.success([])


@router.get("/test-cases", summary="Test case list placeholder")
def list_test_cases() -> ApiResponse[list]:
    return ApiResponse.success([])


@router.get("/collections", summary="Collection list placeholder")
def list_collections() -> ApiResponse[list]:
    return ApiResponse.success([])


@router.get("/reports", summary="Report list placeholder")
def list_reports() -> ApiResponse[list]:
    return ApiResponse.success([])


@router.get("/environments", summary="Environment list placeholder")
def list_environments() -> ApiResponse[list]:
    return ApiResponse.success([])
