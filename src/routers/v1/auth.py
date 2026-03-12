from fastapi import APIRouter, Depends, HTTPException, status, Form
from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession

from src.configurations.database import get_async_session
from src.schemas.auth import TokenResponse
from src.models.seller import Seller
from src.services.auth import verify_password, create_access_token

router = APIRouter(prefix="/auth", tags=["authentication"])


@router.post("/token", response_model=TokenResponse)
async def login_for_access_token(
    username: str = Form(...),
    password: str = Form(...),
    session: AsyncSession = Depends(get_async_session)
):
    query = select(Seller).where(Seller.e_mail == username)
    result = await session.execute(query)
    seller = result.scalar_one_or_none()
    
    if not seller or not verify_password(password, seller.password):
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Incorrect email or password",
            headers={"WWW-Authenticate": "Bearer"},
        )
    
    access_token = create_access_token(
        data={"sub": str(seller.id), "email": seller.e_mail}
    )
    
    return TokenResponse(access_token=access_token)