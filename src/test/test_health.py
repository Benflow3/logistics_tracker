import pytest
from fastapi import status


@pytest.mark.anyio
async def test_readiness_check(client):
    response = await client.get("/api/v1/health/ready")

    assert response.status_code == status.HTTP_200_OK
    assert response.json()["status"] == "ready"
