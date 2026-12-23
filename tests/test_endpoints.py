import pytest
from httpx import ASGITransport, AsyncClient

from app.main import app


@pytest.mark.asyncio
async def test_health():
    async with AsyncClient(
        transport=ASGITransport(app=app), base_url="http://test"
    ) as client:
        resp = await client.get("/")

    assert resp.status_code == 200
    assert resp.json()["status"] == "ok"


@pytest.mark.asyncio
async def test_register_and_login_flow():
    async with AsyncClient(
        transport=ASGITransport(app=app), base_url="http://test"
    ) as client:
        reg = await client.post(
            "/auth/register",
            json={"email": "reader@example.com", "password": "strongpass"},
        )
        
        assert reg.status_code in (201, 400)

        login = await client.post(
            "/auth/login",
            data={"username": "reader@example.com", "password": "strongpass"},
        )
        assert login.status_code == 200
        body = login.json()
        assert "access_token" in body
        assert body["token_type"] == "bearer"