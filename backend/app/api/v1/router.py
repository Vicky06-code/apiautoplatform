from fastapi import APIRouter

from app.api.v1.endpoints import (
    api_endpoints,
    auth,
    collections,
    dashboard,
    debug,
    environments,
    extractions,
    health,
    hooks,
    projects,
    queues,
    reports,
    resources,
    schedules,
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
api_router.include_router(reports.router, tags=["reports"])
api_router.include_router(dashboard.router, tags=["dashboard"])
api_router.include_router(environments.router, tags=["environments"])
api_router.include_router(extractions.router, tags=["extractions"])
api_router.include_router(hooks.router, tags=["hooks"])
api_router.include_router(schedules.router, tags=["schedules"])
api_router.include_router(queues.router, tags=["queues"])
api_router.include_router(resources.router, tags=["resources"])
