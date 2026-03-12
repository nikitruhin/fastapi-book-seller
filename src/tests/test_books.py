import pytest
from fastapi import status
from icecream import ic
from sqlalchemy import select

from src.models.books import Book
from src.models.seller import Seller

API_V1_URL_PREFIX = "/api/v1/books"
API_V1_URL_PREFIX_AUTH = "/api/v1/auth"


async def get_auth_token(async_client, email, password):
    response = await async_client.post(
        f"{API_V1_URL_PREFIX_AUTH}/token",
        data={"username": email, "password": password}
    )
    assert response.status_code == status.HTTP_200_OK
    return response.json()["access_token"]


@pytest.mark.asyncio()
async def test_create_book(async_client, db_session):
    seller = Seller(
        first_name="Test",
        last_name="Seller",
        e_mail="test.seller@example.com",
    )
    seller.set_password("test123")
    db_session.add(seller)
    await db_session.flush()

    token = await get_auth_token(async_client, "test.seller@example.com", "test123")

    data = {
        "title": "Clean Architecture",
        "author": "Robert Martin",
        "count_pages": 300,
        "year": 2025,
        "seller_id": seller.id
    }
    response = await async_client.post(
        f"{API_V1_URL_PREFIX}/",
        json=data,
        headers={"Authorization": f"Bearer {token}"}
    )

    assert response.status_code == status.HTTP_201_CREATED

    result_data = response.json()

    resp_book_id = result_data.pop("id", None)
    assert resp_book_id is not None, "Book id not returned from endpoint"

    assert result_data == {
        "title": "Clean Architecture",
        "author": "Robert Martin",
        "pages": 300,
        "year": 2025,
        "seller_id": seller.id
    }


@pytest.mark.asyncio()
async def test_create_book_with_old_year(async_client, db_session):
    seller = Seller(
        first_name="Test",
        last_name="Seller",
        e_mail="test.seller@example.com",
    )
    seller.set_password("test123")
    db_session.add(seller)
    await db_session.flush()

    token = await get_auth_token(async_client, "test.seller@example.com", "test123")

    data = {
        "title": "Clean Architecture",
        "author": "Robert Martin",
        "count_pages": 300,
        "year": 1986,
        "seller_id": seller.id
    }
    response = await async_client.post(
        f"{API_V1_URL_PREFIX}/",
        json=data,
        headers={"Authorization": f"Bearer {token}"}
    )

    assert response.status_code == status.HTTP_422_UNPROCESSABLE_CONTENT


@pytest.mark.asyncio()
async def test_get_books(db_session, async_client):
    seller = Seller(
        first_name="Test",
        last_name="Seller",
        e_mail="test.seller@example.com",
    )
    seller.set_password("test123")
    db_session.add(seller)
    await db_session.flush()

    token = await get_auth_token(async_client, "test.seller@example.com", "test123")

    book = Book(author="Pushkin", title="Eugeny Onegin", year=2021, pages=104, seller_id=seller.id)
    book_2 = Book(author="Lermontov", title="Mziri", year=2021, pages=108, seller_id=seller.id)

    db_session.add_all([book, book_2])
    await db_session.flush()

    response = await async_client.get(f"{API_V1_URL_PREFIX}/")

    assert response.status_code == status.HTTP_200_OK

    assert len(response.json()["books"]) == 2

    assert response.json() == {
        "books": [
            {
                "title": "Eugeny Onegin",
                "author": "Pushkin",
                "year": 2021,
                "id": book.id,
                "pages": 104,
                "seller_id": seller.id
            },
            {
                "title": "Mziri",
                "author": "Lermontov",
                "year": 2021,
                "id": book_2.id,
                "pages": 108,
                "seller_id": seller.id
            },
        ]
    }


@pytest.mark.asyncio()
async def test_get_single_book(db_session, async_client):
    seller = Seller(
        first_name="Test",
        last_name="Seller",
        e_mail="test.seller@example.com",
    )
    seller.set_password("test123")
    db_session.add(seller)
    await db_session.flush()

    token = await get_auth_token(async_client, "test.seller@example.com", "test123")

    book = Book(author="Pushkin", title="Eugeny Onegin", year=2001, pages=104, seller_id=seller.id)
    book_2 = Book(author="Lermontov", title="Mziri", year=1997, pages=104, seller_id=seller.id)

    db_session.add_all([book, book_2])
    await db_session.flush()

    response = await async_client.get(f"{API_V1_URL_PREFIX}/{book.id}")

    assert response.status_code == status.HTTP_200_OK

    assert response.json() == {
        "title": "Eugeny Onegin",
        "author": "Pushkin",
        "year": 2001,
        "pages": 104,
        "id": book.id,
        "seller_id": seller.id
    }


@pytest.mark.asyncio()
async def test_get_single_book_with_wrong_id(db_session, async_client):
    seller = Seller(
        first_name="Test",
        last_name="Seller",
        e_mail="test.seller@example.com",
    )
    seller.set_password("test123")
    db_session.add(seller)
    await db_session.flush()

    token = await get_auth_token(async_client, "test.seller@example.com", "test123")

    book = Book(author="Pushkin", title="Eugeny Onegin", year=2001, pages=104, seller_id=seller.id)

    db_session.add(book)
    await db_session.flush()

    response = await async_client.get(f"{API_V1_URL_PREFIX}/426548")

    assert response.status_code == status.HTTP_404_NOT_FOUND


@pytest.mark.asyncio()
async def test_update_book(db_session, async_client):
    seller = Seller(
        first_name="Test",
        last_name="Seller",
        e_mail="test.seller@example.com",
    )
    seller.set_password("test123")
    db_session.add(seller)
    await db_session.flush()

    token = await get_auth_token(async_client, "test.seller@example.com", "test123")

    book = Book(author="Pushkin", title="Eugeny Onegin", year=2001, pages=104, seller_id=seller.id)

    db_session.add(book)
    await db_session.flush()

    data = {
        "title": "Mziri",
        "author": "Lermontov",
        "pages": 250,
        "year": 2024,
        "id": book.id,
        "seller_id": seller.id
    }

    response = await async_client.put(
        f"{API_V1_URL_PREFIX}/{book.id}",
        json=data,
        headers={"Authorization": f"Bearer {token}"}
    )

    assert response.status_code == status.HTTP_200_OK
    await db_session.flush()

    res = await db_session.get(Book, book.id)
    assert res.title == "Mziri"
    assert res.author == "Lermontov"
    assert res.pages == 250
    assert res.year == 2024
    assert res.id == book.id
    assert res.seller_id == seller.id


@pytest.mark.asyncio()
async def test_delete_book(db_session, async_client):
    seller = Seller(
        first_name="Test",
        last_name="Seller",
        e_mail="test.seller@example.com",
    )
    seller.set_password("test123")
    db_session.add(seller)
    await db_session.flush()

    token = await get_auth_token(async_client, "test.seller@example.com", "test123")

    book = Book(author="Lermontov", title="Mtziri", pages=510, year=2024, seller_id=seller.id)

    db_session.add(book)
    await db_session.flush()
    ic(book.id)

    response = await async_client.delete(f"{API_V1_URL_PREFIX}/{book.id}")

    assert response.status_code == status.HTTP_204_NO_CONTENT

    await db_session.flush()
    all_books = await db_session.execute(select(Book))
    res = all_books.scalars().all()

    assert len(res) == 0


@pytest.mark.asyncio()
async def test_delete_book_with_invalid_book_id(db_session, async_client):
    seller = Seller(
        first_name="Test",
        last_name="Seller",
        e_mail="test.seller@example.com",
    )
    seller.set_password("test123")
    db_session.add(seller)
    await db_session.flush()

    token = await get_auth_token(async_client, "test.seller@example.com", "test123")

    book = Book(author="Lermontov", title="Mtziri", pages=510, year=2024, seller_id=seller.id)

    db_session.add(book)
    await db_session.flush()

    response = await async_client.delete(f"{API_V1_URL_PREFIX}/{book.id + 1}")

    assert response.status_code == status.HTTP_404_NOT_FOUND