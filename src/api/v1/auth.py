from fastapi import APIRouter, Depends, HTTPException, status
from fastapi.security import OAuth2PasswordRequestForm
from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession

from src.core.dependencies import rate_limit_login
from src.core.security import SecurityUtil
from src.db.base import get_db_session
from src.db.models import User
from src.db.schemas import Token, UserCreate, UserResponse

auth_router = APIRouter(prefix="/api/v1/auth", tags=["Auth"])


@auth_router.post(
    "/register", response_model=UserResponse, status_code=status.HTTP_201_CREATED
)
async def register_user(
    payload: UserCreate, db: AsyncSession = Depends(get_db_session)
):
    query = await db.execute(select(User).where(User.email == payload.email))
    existing_user = query.scalars().first()
    if existing_user:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST, detail="Email already registered"
        )
    new_user = User(
        email=payload.email,
        hashed_password=SecurityUtil.hash_password(payload.password),
        role=payload.role,
    )
    db.add(new_user)
    await db.commit()
    await db.refresh(new_user)
    return new_user


@auth_router.post(
    "/login",
    response_model=Token,
    status_code=status.HTTP_200_OK,
    dependencies=[Depends(rate_limit_login)],
)
async def login_user(
    payload: OAuth2PasswordRequestForm = Depends(),
    db: AsyncSession = Depends(get_db_session),
):
    query = await db.execute(select(User).where(User.email == payload.username))
    user = query.scalars().first()

    if not (
        user and SecurityUtil.verify_password(payload.password, user.hashed_password)
    ):
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Incorrect email or password",
        )

    token = SecurityUtil.create_access_token(subject=user.id)
    return {"access_token": token, "token_type": "bearer"}
