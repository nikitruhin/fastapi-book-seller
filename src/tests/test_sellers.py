import pytest
from fastapi import status
from sqlalchemy import select

from src.models.seller import Seller
from src.models.books import Book

API_V1_URL_PREFIX_SELLER = "/api/v1/seller"
API_V1_URL_PREFIX_AUTH = "/api/v1/auth"


async def get_auth_token(async_client, email, password):
    response = await async_client.post(
        f"{API_V1_URL_PREFIX_AUTH}/token",
        data={"username": email, "password": password}
    )
    assert response.status_code == status.HTTP_200_OK
    return response.json()["access_token"]


@pytest.mark.asyncio()
async def test_create_seller(async_client):
    data = {
        "first_name": "Иван",
        "last_name": "Петров",
        "e_mail": "ivan.petrov@example.com",
        "password": "secret123"
    }
    response = await async_client.post(f"{API_V1_URL_PREFIX_SELLER}/", json=data)

    assert response.status_code == status.HTTP_201_CREATED

    result_data = response.json()
    seller_id = result_data.pop("id", None)
    assert seller_id is not None, "Seller id not returned from endpoint"

    assert "password" not in result_data

    assert result_data == {
        "first_name": "Иван",
        "last_name": "Петров",
        "e_mail": "ivan.petrov@example.com"
    }


@pytest.mark.asyncio()
async def test_create_seller_duplicate_email(async_client, db_session):
    seller = Seller(
        first_name="Иван",
        last_name="Петров",
        e_mail="duplicate@example.com",
    )
    seller.set_password("123")  
    db_session.add(seller)
    await db_session.flush()

    data = {
        "first_name": "Пётр",
        "last_name": "Иванов",
        "e_mail": "duplicate@example.com",
        "password": "456"
    }
    response = await async_client.post(f"{API_V1_URL_PREFIX_SELLER}/", json=data)

    assert response.status_code in (400, 422)


@pytest.mark.asyncio()
async def test_create_seller_invalid_data(async_client):
    invalid_data = {
        "first_name": "",
        "last_name": "Петров",
        "e_mail": "not-an-email",
        "password": "123"
    }
    response = await async_client.post(f"{API_V1_URL_PREFIX_SELLER}/", json=invalid_data)
    assert response.status_code == status.HTTP_422_UNPROCESSABLE_CONTENT


@pytest.mark.asyncio()
async def test_get_sellers_empty(async_client):
    response = await async_client.get(f"{API_V1_URL_PREFIX_SELLER}/")
    assert response.status_code == status.HTTP_200_OK
    assert response.json() == []


@pytest.mark.asyncio()
async def test_get_all_sellers(db_session, async_client):
    seller1 = Seller(
        first_name="Иван",
        last_name="Петров",
        e_mail="ivan@example.com",
    )
    seller1.set_password("123")
    seller2 = Seller(
        first_name="Мария",
        last_name="Сидорова",
        e_mail="maria@example.com",
    )
    seller2.set_password("456")
    db_session.add_all([seller1, seller2])
    await db_session.flush()

    response = await async_client.get(f"{API_V1_URL_PREFIX_SELLER}/")
    assert response.status_code == status.HTTP_200_OK
    data = response.json()
    assert len(data) == 2

    for seller in data:
        assert "password" not in seller

    emails = {s["e_mail"] for s in data}
    assert emails == {"ivan@example.com", "maria@example.com"}


@pytest.mark.asyncio()
async def test_get_seller_by_id(db_session, async_client):
    seller = Seller(
        first_name="Иван",
        last_name="Петров",
        e_mail="ivan@example.com",
    )
    seller.set_password("123")
    db_session.add(seller)
    await db_session.flush()
    seller_id = seller.id

    token = await get_auth_token(async_client, "ivan@example.com", "123")

    response = await async_client.get(
        f"{API_V1_URL_PREFIX_SELLER}/{seller_id}",
        headers={"Authorization": f"Bearer {token}"}
    )
    
    assert response.status_code == status.HTTP_200_OK
    data = response.json()
    assert data["id"] == seller_id
    assert data["first_name"] == seller.first_name
    assert data["last_name"] == seller.last_name
    assert data["e_mail"] == seller.e_mail
    assert "password" not in data
    assert "books" in data
    assert isinstance(data["books"], list)


@pytest.mark.asyncio()
async def test_get_seller_not_found(async_client):
    response = await async_client.get(f"{API_V1_URL_PREFIX_SELLER}/99999")
    assert response.status_code == status.HTTP_401_UNAUTHORIZED


@pytest.mark.asyncio()
async def test_update_seller_put(db_session, async_client):
    seller = Seller(
        first_name="Иван",
        last_name="Петров",
        e_mail="ivan@example.com",
    )
    seller.set_password("old")
    db_session.add(seller)
    await db_session.flush()
    seller_id = seller.id

    token = await get_auth_token(async_client, "ivan@example.com", "old")

    update_data = {
        "first_name": "Пётр",
        "last_name": "Иванов",
        "e_mail": "petr@example.com",
        "password": "new"
    }
    
    response = await async_client.put(
        f"{API_V1_URL_PREFIX_SELLER}/{seller_id}",
        json=update_data,
        headers={"Authorization": f"Bearer {token}"}
    )
    
    assert response.status_code == status.HTTP_200_OK
    data = response.json()
    assert data["id"] == seller_id
    assert data["first_name"] == update_data["first_name"]
    assert data["last_name"] == update_data["last_name"]
    assert data["e_mail"] == update_data["e_mail"]
    assert "password" not in data

    await db_session.refresh(seller)
    assert seller.first_name == update_data["first_name"]
    assert seller.last_name == update_data["last_name"]
    assert seller.e_mail == update_data["e_mail"]
    assert seller.password != "old"


@pytest.mark.asyncio()
async def test_update_seller_not_found(async_client, db_session):
    seller = Seller(
        first_name="Иван",
        last_name="Петров",
        e_mail="ivan@example.com",
    )
    seller.set_password("old")
    db_session.add(seller)
    await db_session.flush()

    token = await get_auth_token(async_client, "ivan@example.com", "old")

    update_data = {
        "first_name": "Пётр",
        "last_name": "Иванов",
        "e_mail": "petr@example.com",
        "password": "new"
    }
    response = await async_client.put(
        f"{API_V1_URL_PREFIX_SELLER}/99999",
        json=update_data,
        headers={"Authorization": f"Bearer {token}"}
    )
    assert response.status_code == status.HTTP_403_FORBIDDEN


@pytest.mark.asyncio()
async def test_delete_seller(db_session, async_client):
    seller = Seller(
        first_name="Иван",
        last_name="Петров",
        e_mail="ivan@example.com",
    )
    seller.set_password("123")
    db_session.add(seller)
    await db_session.flush()
    seller_id = seller.id

    token = await get_auth_token(async_client, "ivan@example.com", "123")

    response = await async_client.delete(
        f"{API_V1_URL_PREFIX_SELLER}/{seller_id}",
        headers={"Authorization": f"Bearer {token}"}
    )
    assert response.status_code == status.HTTP_204_NO_CONTENT

    deleted_seller = await db_session.get(Seller, seller_id)
    assert deleted_seller is None


@pytest.mark.asyncio()
async def test_delete_seller_not_found(async_client, db_session):
    seller = Seller(
        first_name="Иван",
        last_name="Петров",
        e_mail="ivan@example.com",
    )
    seller.set_password("123")
    db_session.add(seller)
    await db_session.flush()

    token = await get_auth_token(async_client, "ivan@example.com", "123")

    response = await async_client.delete(
        f"{API_V1_URL_PREFIX_SELLER}/99999",
        headers={"Authorization": f"Bearer {token}"}
    )
    assert response.status_code == status.HTTP_403_FORBIDDEN


@pytest.mark.asyncio()
async def test_seller_with_books_relation(db_session, async_client):
    seller = Seller(
        first_name="Иван",
        last_name="Петров",
        e_mail="ivan@example.com",
    )
    seller.set_password("123")
    db_session.add(seller)
    await db_session.flush()

    token = await get_auth_token(async_client, "ivan@example.com", "123")

    book = Book(
        title="Тестовая книга",
        author="Автор",
        year=2024,
        pages=100,
        seller_id=seller.id
    )
    db_session.add(book)
    await db_session.flush()

    response = await async_client.get(
        f"{API_V1_URL_PREFIX_SELLER}/{seller.id}",
        headers={"Authorization": f"Bearer {token}"}
    )
    assert response.status_code == status.HTTP_200_OK
    data = response.json()
    assert "books" in data
    assert len(data["books"]) == 1
    book_data = data["books"][0]
    assert book_data["id"] == book.id
    assert book_data["title"] == book.title
    assert book_data["author"] == book.author


@pytest.mark.asyncio()
async def test_cascade_delete_seller_with_books(db_session, async_client):
    seller = Seller(
        first_name="Иван",
        last_name="Петров",
        e_mail="ivan@example.com",
    )
    seller.set_password("123")
    db_session.add(seller)
    await db_session.flush()

    token = await get_auth_token(async_client, "ivan@example.com", "123")

    book = Book(
        title="Тестовая книга",
        author="Автор",
        year=2024,
        pages=100,
        seller_id=seller.id
    )
    db_session.add(book)
    await db_session.flush()
    book_id = book.id

    response = await async_client.delete(
        f"{API_V1_URL_PREFIX_SELLER}/{seller.id}",
        headers={"Authorization": f"Bearer {token}"}
    )
    assert response.status_code == status.HTTP_204_NO_CONTENT

    deleted_book = await db_session.get(Book, book_id)
    assert deleted_book is None