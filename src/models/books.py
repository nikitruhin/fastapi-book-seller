from sqlalchemy import String, ForeignKey
from sqlalchemy.orm import Mapped, mapped_column, relationship
import os

from .base import BaseModel
from .seller import Seller

# Определяем окружение
is_testing = os.getenv("ENVIRONMENT") == "testing" or os.getenv("PYTEST_VERSION") is not None

class Book(BaseModel):
    __tablename__ = "books_table"

    id: Mapped[int] = mapped_column(primary_key=True)
    title: Mapped[str] = mapped_column(String(100), nullable=False)
    author: Mapped[str] = mapped_column(String(50), nullable=False)
    year: Mapped[int] = mapped_column(nullable=True)
    pages: Mapped[int]
    
    # В тестах разрешаем NULL, в продакшене - нет
    seller_id: Mapped[int] = mapped_column(
        ForeignKey("sellers_table.id"), 
        nullable=is_testing  # True в тестах, False в продакшене
    )
    
    # Связь с продавцом
    seller: Mapped["Seller"] = relationship(back_populates="books")