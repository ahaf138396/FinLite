from fastapi import APIRouter, Depends, HTTPException, status
from fastapi.security import OAuth2PasswordRequestForm
from sqlalchemy.ext.asyncio import AsyncSession

from app.core.auth import get_current_active_user
from app.core.security import token_service
from app.db.session import get_session
from app.schemas.user import LoginRequest, Token, UserCreate, UserRead
from app.services import auth as auth_service

router = APIRouter(prefix="/auth", tags=["Auth"])


@router.post("/signup", response_model=UserRead)
async def signup(user: UserCreate, session: AsyncSession = Depends(get_session)):
    return await auth_service.create_user(session, user)


@router.post("/login", response_model=Token)
async def login(form_data: OAuth2PasswordRequestForm = Depends(), session: AsyncSession = Depends(get_session)):
    user = await auth_service.authenticate_user(session, form_data.username, form_data.password)
    tokens = await auth_service.issue_tokens(user)
    return Token(**tokens)


@router.post("/refresh", response_model=Token)
async def refresh(token: str, session: AsyncSession = Depends(get_session)):
    tokens = await auth_service.refresh_tokens(token)
    return Token(**tokens)


@router.post("/logout")
async def logout(token: str):
    await auth_service.logout(token)
    return {"message": "Logged out"}


@router.get("/me", response_model=UserRead)
async def read_me(current_user=Depends(get_current_active_user)):
    return current_user
