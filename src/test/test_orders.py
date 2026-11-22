import pytest
from fastapi import status


async def create_user_and_get_token(client, email: str, role: str) -> str:
    register_payload = {"email": email, "password": "password234", "role": role}
    await client.post("/api/v1/auth/register", json=register_payload)

    login_form_data = {
        "username": register_payload["email"],
        "password": register_payload["password"],
    }
    login_response = await client.post("/api/v1/auth/login", data=login_form_data)
    return login_response.json()["access_token"]


@pytest.mark.anyio
async def test_full_order_lifecycle_and_rbac(client):
    customer_token = await create_user_and_get_token(
        client, "customer1@example.com", "customer"
    )
    driver_token = await create_user_and_get_token(
        client, "driver1@example.com", "driver"
    )

    customer_headers = {"Authorization": f"Bearer {customer_token}"}
    driver_headers = {"Authorization": f"Bearer {driver_token}"}

    order_payload = {"pickup_address": "2 amiral", "dropoff_address": "23 bourdillon"}

    create_res = await client.post(
        "/api/v1/orders/", json=order_payload, headers=customer_headers
    )

    assert create_res.status_code == status.HTTP_201_CREATED
    order_data = create_res.json()
    order_id = order_data["id"]
    assert order_data["status"] == "pending"

    forbidden_res = await client.patch(
        f"/api/v1/orders/{order_id}/accept", headers=customer_headers
    )
    assert forbidden_res.status_code == status.HTTP_403_FORBIDDEN

    avail_res = await client.get("/api/v1/orders/available", headers=driver_headers)

    assert avail_res.status_code == status.HTTP_200_OK
    assert len(avail_res.json()) >= 1

    accept_res = await client.patch(
        f"/api/v1/orders/{order_id}/accept", headers=driver_headers
    )
    assert accept_res.status_code == status.HTTP_200_OK
    assert accept_res.json()["status"] == "accepted"

    bad_jump_res = await client.patch(
        f"/api/v1/orders/{order_id}/deliver", headers=driver_headers
    )
    assert bad_jump_res.status_code == status.HTTP_400_BAD_REQUEST

    pickup_res = await client.patch(
        f"/api/v1/orders/{order_id}/pickup", headers=driver_headers
    )
    assert pickup_res.status_code == status.HTTP_200_OK
    assert pickup_res.json()["status"] == "in_route"

    deliver_res = await client.patch(
        f"/api/v1/orders/{order_id}/deliver", headers=driver_headers
    )
    assert deliver_res.status_code == status.HTTP_200_OK
    assert deliver_res.json()["status"] == "delivered"
