from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy.exc import IntegrityError
from typing import List

from src.configurations.database import get_async_session
from src.schemas.seller import SellerCreate, SellerUpdate, Seller as SellerSchema, SellerWithBooks
from src.services.seller import SellerService
from src.services.auth import get_current_seller
from src.models.seller import Seller

router = APIRouter(prefix="/seller", tags=["sellers"])


@router.post("/", response_model=SellerSchema, status_code=status.HTTP_201_CREATED)
async def create_seller(
    seller_data: SellerCreate,
    session: AsyncSession = Depends(get_async_session)
):
    try:
        seller = await SellerService(session).create_seller(seller_data)
        return seller
    except IntegrityError as e:
        if "ix_sellers_table_e_mail" in str(e.orig):
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail="Seller with this email already exists"
            )
        raise e


@router.get("/", response_model=List[SellerSchema])
async def get_all_sellers(
    session: AsyncSession = Depends(get_async_session)
):
    sellers = await SellerService(session).get_all_sellers()
    return sellers


@router.get("/{seller_id}", response_model=SellerWithBooks)
async def get_seller(
    seller_id: int,
    session: AsyncSession = Depends(get_async_session),
    current_seller: Seller = Depends(get_current_seller)
):
    if current_seller.id != seller_id:
        raise HTTPException(status_code=403, detail="Not authorized to view this seller")
    
    seller = await SellerService(session).get_seller_by_id(seller_id)
    if not seller:
        raise HTTPException(status_code=404, detail="Seller not found")
    return seller


@router.put("/{seller_id}", response_model=SellerSchema)
async def update_seller(
    seller_id: int,
    update_data: SellerUpdate,
    session: AsyncSession = Depends(get_async_session),
    current_seller: Seller = Depends(get_current_seller)
):
    if current_seller.id != seller_id:
        raise HTTPException(status_code=403, detail="Not authorized to update this seller")
    
    update_dict = update_data.model_dump(exclude_unset=True)
    seller = await SellerService(session).update_seller(seller_id, update_dict)
    if not seller:
        raise HTTPException(status_code=404, detail="Seller not found")
    return seller


@router.delete("/{seller_id}", status_code=status.HTTP_204_NO_CONTENT)
async def delete_seller(
    seller_id: int,
    session: AsyncSession = Depends(get_async_session),
    current_seller: Seller = Depends(get_current_seller)
):
    if current_seller.id != seller_id:
        raise HTTPException(status_code=403, detail="Not authorized to delete this seller")
    
    deleted = await SellerService(session).delete_seller(seller_id)
    if not deleted:
        raise HTTPException(status_code=404, detail="Seller not found")
    return None