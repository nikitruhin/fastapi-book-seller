from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.ext.asyncio import AsyncSession
from typing import List

from src.configurations.database import get_async_session
from src.schemas.books import IncomingBook, ReturnedBook, ReturnedAllBooks
from src.services.books import BookService
from src.services.auth import get_current_seller
from src.models.seller import Seller

router = APIRouter(prefix="/books", tags=["books"])


@router.post("/", response_model=ReturnedBook, status_code=status.HTTP_201_CREATED)
async def create_book(
    book: IncomingBook,
    session: AsyncSession = Depends(get_async_session),
    current_seller: Seller = Depends(get_current_seller)
):
    if book.seller_id != current_seller.id:
        raise HTTPException(status_code=403, detail="Not authorized to create book for another seller")
    
    new_book = await BookService(session).add_book(book)
    return new_book


@router.get("/", response_model=ReturnedAllBooks)
async def get_all_books(
    session: AsyncSession = Depends(get_async_session)
):
    books = await BookService(session).get_all_books()
    return {"books": books}


@router.get("/{book_id}", response_model=ReturnedBook)
async def get_single_book(
    book_id: int,
    session: AsyncSession = Depends(get_async_session)
):
    book = await BookService(session).get_single_book(book_id)
    if not book:
        raise HTTPException(status_code=404, detail="Book not found")
    return book


@router.put("/{book_id}", response_model=ReturnedBook)
async def update_book(
    book_id: int,
    book_data: ReturnedBook,
    session: AsyncSession = Depends(get_async_session),
    current_seller: Seller = Depends(get_current_seller)
):
    existing_book = await BookService(session).get_single_book(book_id)
    if not existing_book:
        raise HTTPException(status_code=404, detail="Book not found")
    
    if existing_book.seller_id != current_seller.id:
        raise HTTPException(status_code=403, detail="Not authorized to update this book")
    
    updated_book = await BookService(session).update_book(book_id, book_data)
    return updated_book


@router.delete("/{book_id}", status_code=status.HTTP_204_NO_CONTENT)
async def delete_book(
    book_id: int,
    session: AsyncSession = Depends(get_async_session)
):
    deleted = await BookService(session).delete_book(book_id)
    if not deleted:
        raise HTTPException(status_code=404, detail="Book not found")
    return None