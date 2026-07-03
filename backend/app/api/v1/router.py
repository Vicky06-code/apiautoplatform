from fastapi import APIRouter

from app.api.v1.endpoints import (
    api_endpoints,
    auth,
    collections,
    debug,
    environments,
    extractions,
    health,
    projects,
    resources,
    test_cases,
)

api_router = APIRouter()
api_router.include_router(health.router, tags=["health"])
api_router.include_router(auth.router, prefix="/auth", tags=["auth"])
api_router.include_router(projects.router, tags=["projects"])
api_router.include_router(api_endpoints.router, tags=["api-endpoints"])
api_router.include_router(debug.router, tags=["debug"])
api_router.include_router(test_cases.router, tags=["test-cases"])
api_router.include_router(collections.router, tags=["collections"])
api_router.include_router(environments.router, tags=["environments"])
api_router.include_router(extractions.router, tags=["extractions"])
api_router.include_router(resources.router, tags=["resources"])
