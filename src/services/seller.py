from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy.orm import selectinload

from src.models.seller import Seller
from src.schemas.seller import SellerCreate

__all__ = ["SellerService"]


class SellerService:
    def __init__(self, session: AsyncSession) -> None:
        self.session = session

    async def create_seller(self, seller_data: SellerCreate) -> Seller:
        new_seller = Seller(
            first_name=seller_data.first_name,
            last_name=seller_data.last_name,
            e_mail=seller_data.e_mail,
        )
        new_seller.set_password(seller_data.password)
        
        self.session.add(new_seller)
        await self.session.flush()
        await self.session.refresh(new_seller)
        return new_seller

    async def get_all_sellers(self) -> list[Seller]:
        query = select(Seller)
        result = await self.session.execute(query)
        return result.scalars().all()

    async def get_seller_by_id(self, seller_id: int) -> Seller | None:
        query = select(Seller).where(Seller.id == seller_id).options(selectinload(Seller.books))
        result = await self.session.execute(query)
        return result.scalar_one_or_none()

    async def update_seller(self, seller_id: int, update_data: dict) -> Seller | None:
        if seller := await self.session.get(Seller, seller_id):
            if "first_name" in update_data and update_data["first_name"] is not None:
                seller.first_name = update_data["first_name"]
            if "last_name" in update_data and update_data["last_name"] is not None:
                seller.last_name = update_data["last_name"]
            if "e_mail" in update_data and update_data["e_mail"] is not None:
                seller.e_mail = update_data["e_mail"]
            if "password" in update_data and update_data["password"] is not None:
                seller.set_password(update_data["password"])
            
            await self.session.flush()
            await self.session.refresh(seller)
            return seller
        return None

    async def delete_seller(self, seller_id: int) -> bool:
        if seller := await self.session.get(Seller, seller_id):
            await self.session.delete(seller)
            await self.session.commit()
            return True
        return False