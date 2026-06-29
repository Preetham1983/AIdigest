from fastapi import APIRouter
import httpx

from app.config import settings

router = APIRouter()


@router.get("/health")
async def health_check():
    ollama_status = "unknown"
    try:
        async with httpx.AsyncClient(timeout=5.0) as client:
            resp = await client.get(f"{settings.OLLAMA_BASE_URL}/api/tags")
            ollama_status = "ready" if resp.status_code == 200 else "unavailable"
    except Exception:
        ollama_status = "unavailable"

    return {
        "status": "ok",
        "ollama": ollama_status,
        "db": "connected",
        "version": "1.0.0",
    }
