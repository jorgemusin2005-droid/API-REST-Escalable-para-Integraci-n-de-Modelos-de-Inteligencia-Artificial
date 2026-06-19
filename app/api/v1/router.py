from fastapi import APIRouter

from app.api.v1.endpoints import (
    analysis,
    analytics,
    auth,
    documents,
    health,
    projects,
    users,
)

api_router = APIRouter()

api_router.include_router(auth.router, prefix="/auth", tags=["Auth"])
api_router.include_router(users.router, prefix="/users", tags=["Users"])
api_router.include_router(projects.router, prefix="/projects", tags=["Projects"])
api_router.include_router(documents.router, tags=["Documents"])
api_router.include_router(analysis.router, tags=["Analysis"])
api_router.include_router(analytics.router, tags=["Analytics"])
api_router.include_router(health.router, tags=["Health"])
