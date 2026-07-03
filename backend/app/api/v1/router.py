from fastapi import APIRouter

from app.api.v1.endpoints import auth, health, resources

api_router = APIRouter()
api_router.include_router(health.router, tags=["health"])
api_router.include_router(auth.router, prefix="/auth", tags=["auth"])
api_router.include_router(resources.router, tags=["resources"])
