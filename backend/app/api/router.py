from fastapi import APIRouter

from app.api.v1 import auth, health, digests, sources, personas, pipeline, delivery

api_router = APIRouter()

api_router.include_router(health.router, prefix="/v1", tags=["health"])
api_router.include_router(auth.router, prefix="/v1/auth", tags=["auth"])
api_router.include_router(digests.router, prefix="/v1/digests", tags=["digests"])
api_router.include_router(sources.router, prefix="/v1/sources", tags=["sources"])
api_router.include_router(personas.router, prefix="/v1/personas", tags=["personas"])
api_router.include_router(pipeline.router, prefix="/v1/pipeline", tags=["pipeline"])
api_router.include_router(delivery.router, prefix="/v1/delivery", tags=["delivery"])
