import time

import uvicorn
from fastapi import Depends, FastAPI, Request
from sqlalchemy import text
from sqlalchemy.ext.asyncio import AsyncSession

from src.api.v1.auth import auth_router
from src.api.v1.orders import orders_router
from src.api.v1.tracking import tracking_router
from src.api.v1.ws import ws_router
from src.core.logging_config import logger
from src.db.base import get_db_session
from src.services.redis_service import redis_client

app = FastAPI(
    title="FlashRoute Backend Engine",
    description="Production-grade logistics tracking API Engine",
    version="0.1.0",
)


@app.middleware("http")
async def log_requests(request: Request, call_next):
    start_time = time.perf_counter()
    response = await call_next(request)
    duration_ms = (time.perf_counter() - start_time) * 1000

    logger.info(
        f"{request.method} {request.url.path} "
        f"- Status: {response.status_code} "
        f"- Duration: {duration_ms:.2f}ms"
    )
    return response


app.include_router(auth_router)
app.include_router(orders_router)
app.include_router(ws_router)
app.include_router(tracking_router)


@app.get("/api/v1/health", tags=["Infrastructure"])
async def health_check():
    """
    Global Health Check endpoint to verify server status.
    """
    return {"status": "healthy", "version": "0.1.0"}


@app.get("/api/v1/health/ready", tags=["Infrastructure"])
async def readiness_check(db: AsyncSession = Depends(get_db_session)):
    await db.execute(text("SELECT 1"))
    await redis_client.ping()
    return {"status": "ready", "version": "0.1.0"}


if __name__ == "__main__":
    uvicorn.run("src.main:app", reload=True, host="0.0.0.0", port=8000)
