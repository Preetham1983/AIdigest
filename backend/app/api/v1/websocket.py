import asyncio
from fastapi import APIRouter, WebSocket, WebSocketDisconnect
from app.core.logging import get_logger

logger = get_logger(__name__)

router = APIRouter()

active_connections: dict[int, list[WebSocket]] = {}


async def broadcast_pipeline_event(job_id: int, event: dict) -> None:
    connections = active_connections.get(job_id, [])
    for ws in connections:
        try:
            await ws.send_json(event)
        except Exception:
            pass


@router.websocket("/ws/pipeline/{job_id}")
async def pipeline_ws(websocket: WebSocket, job_id: int):
    await websocket.accept()

    if job_id not in active_connections:
        active_connections[job_id] = []
    active_connections[job_id].append(websocket)

    logger.info("ws_connected", job_id=job_id)

    try:
        while True:
            await websocket.receive_text()
    except WebSocketDisconnect:
        active_connections[job_id].remove(websocket)
        if not active_connections[job_id]:
            del active_connections[job_id]
        logger.info("ws_disconnected", job_id=job_id)
