from fastapi import APIRouter, Depends, status

from src.api.v1.ws import manager
from src.core.dependencies import require_role
from src.db.models import User, UserRole
from src.db.schemas import LocationUpdate
from src.services.redis_service import update_driver_location

tracking_router = APIRouter(prefix="/api/v1/driver", tags=["Tracking"])


@tracking_router.post("/location", status_code=status.HTTP_202_ACCEPTED)
async def push_driver_location(
    payload: LocationUpdate,
    current_user: User = Depends(require_role(UserRole.DRIVER)),
):
    await update_driver_location(
        driver_id=current_user.id,
        latitude=payload.latitude,
        longitude=payload.longitude,
    )

    telemetry_packet = {
        "driver_id": str(current_user.id),
        "latitude": payload.latitude,
        "longitude": payload.longitude,
    }
    await manager.broadcast(telemetry_packet)
    return {"status": "location_updated"}
