from uuid import UUID

from redis.asyncio import Redis

from src.core.config import settings

redis_client = Redis.from_url(settings.REDIS_URL, decode_responses=True)

DRIVER_LOCATION_KEY = "active_drivers:locations"


async def update_driver_location(
    driver_id: UUID, latitude: float, longitude: float
) -> None:
    await redis_client.geoadd(
        DRIVER_LOCATION_KEY,
        (longitude, latitude, f"driver_id:{driver_id}"),
    )


async def get_driver_location(driver_id: UUID) -> dict[str, UUID | float] | None:
    pos = await redis_client.geopos(DRIVER_LOCATION_KEY, f"driver_id:{driver_id}")
    if pos and pos[0]:
        lon, lat = pos[0]
        return {
            "driver_id": driver_id,
            "latitude": float(lat),
            "longitude": float(lon),
        }
    return None
