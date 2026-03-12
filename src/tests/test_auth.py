import pytest
from fastapi import status

from src.models.seller import Seller

API_V1_URL_PREFIX_AUTH = "/api/v1/auth"


@pytest.mark.asyncio()
async def test_login_success(async_client, db_session):
    seller = Seller(
        first_name="Иван",
        last_name="Петров",
        e_mail="ivan@example.com",
    )
    seller.set_password("123")  
    db_session.add(seller)
    await db_session.flush()

    response = await async_client.post(
        f"{API_V1_URL_PREFIX_AUTH}/token",
        data={"username": "ivan@example.com", "password": "123"}
    )

    assert response.status_code == status.HTTP_200_OK
    data = response.json()
    assert "access_token" in data
    assert data["token_type"] == "bearer"


@pytest.mark.asyncio()
async def test_login_wrong_password(async_client, db_session):
    seller = Seller(
        first_name="Иван",
        last_name="Петров",
        e_mail="ivan@example.com",
    )
    seller.set_password("123")
    db_session.add(seller)
    await db_session.flush()

    response = await async_client.post(
        f"{API_V1_URL_PREFIX_AUTH}/token",
        data={"username": "ivan@example.com", "password": "wrong"}
    )

    assert response.status_code == status.HTTP_401_UNAUTHORIZED


@pytest.mark.asyncio()
async def test_login_nonexistent_user(async_client):
    response = await async_client.post(
        f"{API_V1_URL_PREFIX_AUTH}/token",
        data={"username": "nonexistent@example.com", "password": "123"}
    )

    assert response.status_code == status.HTTP_401_UNAUTHORIZED


@pytest.mark.asyncio()
async def test_protected_endpoint_without_token(async_client):
    response = await async_client.get("/api/v1/seller/1")
    assert response.status_code == status.HTTP_401_UNAUTHORIZED


@pytest.mark.asyncio()
async def test_protected_endpoint_with_invalid_token(async_client):
    response = await async_client.get(
        "/api/v1/seller/1",
        headers={"Authorization": "Bearer invalid_token"}
    )
    assert response.status_code == status.HTTP_401_UNAUTHORIZED