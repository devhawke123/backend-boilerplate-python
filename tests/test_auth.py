import pytest
from httpx import AsyncClient


@pytest.mark.asyncio
async def test_register_login_me_refresh(client: AsyncClient, api_prefix: str) -> None:
    register_response = await client.post(
        f"{api_prefix}/auth/register",
        json={
            "email": "user@example.com",
            "password": "securepass123",
            "full_name": "Test User",
        },
    )
    assert register_response.status_code == 201
    tokens = register_response.json()
    assert "access_token" in tokens
    assert "refresh_token" in tokens
    assert tokens["token_type"] == "bearer"

    login_response = await client.post(
        f"{api_prefix}/auth/login",
        data={"username": "user@example.com", "password": "securepass123"},
    )
    assert login_response.status_code == 200
    login_tokens = login_response.json()
    access_token = login_tokens["access_token"]
    refresh_token = login_tokens["refresh_token"]

    me_response = await client.get(
        f"{api_prefix}/auth/me",
        headers={"Authorization": f"Bearer {access_token}"},
    )
    assert me_response.status_code == 200
    me_data = me_response.json()
    assert me_data["email"] == "user@example.com"
    assert me_data["full_name"] == "Test User"

    refresh_response = await client.post(
        f"{api_prefix}/auth/refresh",
        json={"refresh_token": refresh_token},
    )
    assert refresh_response.status_code == 200
    assert "access_token" in refresh_response.json()


@pytest.mark.asyncio
async def test_register_duplicate_email(client: AsyncClient, api_prefix: str) -> None:
    payload = {
        "email": "duplicate@example.com",
        "password": "securepass123",
    }
    first = await client.post(f"{api_prefix}/auth/register", json=payload)
    assert first.status_code == 201

    second = await client.post(f"{api_prefix}/auth/register", json=payload)
    assert second.status_code == 409
    assert second.json()["code"] == "EMAIL_EXISTS"


@pytest.mark.asyncio
async def test_update_profile(client: AsyncClient, api_prefix: str) -> None:
    register = await client.post(
        f"{api_prefix}/auth/register",
        json={
            "email": "profile@example.com",
            "password": "securepass123",
            "full_name": "Old Name",
        },
    )
    token = register.json()["access_token"]

    update = await client.patch(
        f"{api_prefix}/users/me",
        headers={"Authorization": f"Bearer {token}"},
        json={"full_name": "New Name"},
    )
    assert update.status_code == 200
    assert update.json()["full_name"] == "New Name"
