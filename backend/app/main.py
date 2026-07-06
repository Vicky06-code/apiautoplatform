from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware

from app.api.v1.endpoints import (
    api_endpoints,
    collections,
    dashboard,
    debug,
    environments,
    extractions,
    hooks,
    projects,
    queues,
    reports,
    schedules,
    test_cases,
)
from app.api.v1.router import api_router
from app.core.config import settings
from app.core.exceptions import register_exception_handlers
from app.db.init_db import init_db
from app.db.session import engine
from app.schemas.response import ApiResponse


def create_app() -> FastAPI:
    app = FastAPI(
        title=settings.PROJECT_NAME,
        version="0.1.0",
        description="Enterprise API automation testing platform backend.",
        openapi_url=f"{settings.API_V1_PREFIX}/openapi.json",
        docs_url="/docs",
        redoc_url="/redoc",
    )

    app.add_middleware(
        CORSMiddleware,
        allow_origins=settings.cors_origins,
        allow_credentials=True,
        allow_methods=["*"],
        allow_headers=["*"],
    )

    register_exception_handlers(app)
    app.include_router(projects.router, prefix="/api", tags=["projects"])
    app.include_router(api_endpoints.router, prefix="/api", tags=["api-endpoints"])
    app.include_router(debug.router, prefix="/api", tags=["debug"])
    app.include_router(test_cases.router, prefix="/api", tags=["test-cases"])
    app.include_router(collections.router, prefix="/api", tags=["collections"])
    app.include_router(reports.router, prefix="/api", tags=["reports"])
    app.include_router(dashboard.router, prefix="/api", tags=["dashboard"])
    app.include_router(environments.router, prefix="/api", tags=["environments"])
    app.include_router(extractions.router, prefix="/api", tags=["extractions"])
    app.include_router(hooks.router, prefix="/api", tags=["hooks"])
    app.include_router(schedules.router, prefix="/api", tags=["schedules"])
    app.include_router(queues.router, prefix="/api", tags=["queues"])
    app.include_router(api_router, prefix=settings.API_V1_PREFIX)

    @app.get("/health", tags=["health"], summary="Root health check")
    def root_health_check() -> ApiResponse[dict[str, str]]:
        return ApiResponse.success({"status": "ok"})

    @app.on_event("startup")
    def on_startup() -> None:
        init_db(engine)

    return app


app = create_app()
