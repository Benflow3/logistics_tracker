from uuid import UUID, uuid4

import pytest
from fastapi import status
from fastapi.testclient import TestClient

from src.core.dependencies import get_current_user
from src.core.security import SecurityUtil
from src.db.models import User, UserRole
from src.main import app
from src.services.redis_service import get_driver_location


async def create_user_and_get_token(client, email: str, role: str) -> tuple[str, UUID]:
    register_payload = {"email": email, "password": "string234", "role": role}
    register_response = await client.post(
        "/api/v1/auth/register", json=register_payload
    )
    assert register_response.status_code == status.HTTP_201_CREATED
    user_id = UUID(register_response.json()["id"])

    login_response = await client.post(
        "/api/v1/auth/login",
        data={"username": email, "password": register_payload["password"]},
    )
    assert login_response.status_code == status.HTTP_200_OK
    return login_response.json()["access_token"], user_id


@pytest.mark.anyio
async def test_driver_telemetry_and_rbac(client):
    driver_token, driver_id = await create_user_and_get_token(
        client, email="driver_gps@example.com", role="driver"
    )
    customer_token, _ = await create_user_and_get_token(
        client, email="cus_gps@example.com", role="customer"
    )
    gps_payload = {"latitude": 6.4281, "longitude": 3.4219}

    forbidden_res = await client.post(
        "/api/v1/driver/location",
        json=gps_payload,
        headers={"Authorization": f"Bearer {customer_token}"},
    )
    assert forbidden_res.status_code == status.HTTP_403_FORBIDDEN

    response = await client.post(
        "/api/v1/driver/location",
        json=gps_payload,
        headers={"Authorization": f"Bearer {driver_token}"},
    )
    assert response.status_code == status.HTTP_202_ACCEPTED
    assert response.json()["status"] == "location_updated"

    saved_location = await get_driver_location(driver_id=driver_id)
    assert saved_location is not None
    assert round(saved_location["latitude"], 4) == gps_payload["latitude"]
    assert round(saved_location["longitude"], 4) == gps_payload["longitude"]


@pytest.mark.anyio
async def test_login_rate_limiter(client):
    login_data = {"username": "nonexisting@example.com", "password": "incorrect"}

    for _ in range(5):
        response = await client.post("/api/v1/auth/login", data=login_data)
        assert response.status_code == status.HTTP_401_UNAUTHORIZED

    blocked_response = await client.post("/api/v1/auth/login", data=login_data)
    assert blocked_response.status_code == status.HTTP_429_TOO_MANY_REQUESTS


@pytest.mark.anyio
async def test_websocket_broadcast(monkeypatch):
    driver_id = uuid4()
    test_driver = User(
        id=driver_id,
        email="driver_ws@example.com",
        hashed_password="unused",
        role=UserRole.DRIVER,
    )

    async def override_get_current_user() -> User:
        return test_driver

    async def skip_redis_write(*args, **kwargs) -> None:
        return None

    previous_override = app.dependency_overrides.get(get_current_user)
    app.dependency_overrides[get_current_user] = override_get_current_user
    monkeypatch.setattr("src.api.v1.tracking.update_driver_location", skip_redis_write)

    dispatcher_token = SecurityUtil.create_access_token(subject=uuid4())
    driver_token = SecurityUtil.create_access_token(subject=driver_id)
    try:
        with TestClient(app) as client:
            with client.websocket_connect(
                f"/api/v1/ws/dispatch?token={dispatcher_token}"
            ) as websocket:
                response = client.post(
                    "/api/v1/driver/location",
                    json={"latitude": 6.5244, "longitude": 3.3792},
                    headers={"Authorization": f"Bearer {driver_token}"},
                )
                assert response.status_code == status.HTTP_202_ACCEPTED

                message = websocket.receive_json()
                assert message == {
                    "driver_id": str(driver_id),
                    "latitude": 6.5244,
                    "longitude": 3.3792,
                }
    finally:
        if previous_override is None:
            app.dependency_overrides.pop(get_current_user, None)
        else:
            app.dependency_overrides[get_current_user] = previous_override
