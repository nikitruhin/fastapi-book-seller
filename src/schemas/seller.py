from pydantic import BaseModel, ConfigDict, field_validator
from typing import List, Optional

from .books import ReturnedBook


class SellerBase(BaseModel):
    first_name: str
    last_name: str
    e_mail: str


class SellerCreate(SellerBase):
    password: str
    
    @field_validator('first_name')
    @classmethod
    def validate_first_name(cls, v: str) -> str:
        if not v or len(v.strip()) == 0:
            raise ValueError('First name cannot be empty')
        return v.strip()
    
    @field_validator('e_mail')
    @classmethod
    def validate_email(cls, v: str) -> str:
        if '@' not in v:
            raise ValueError('Invalid email format')
        return v


class SellerUpdate(SellerBase):
    password: Optional[str] = None


class Seller(SellerBase):
    id: int
    model_config = ConfigDict(from_attributes=True)


class SellerWithBooks(Seller):
    books: List[ReturnedBook] = []