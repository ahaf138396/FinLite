from fastapi import HTTPException, status
from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession

from app.core.security import get_password_hash, token_service, verify_password
from app.models.user import User
from app.schemas.user import UserCreate
from app.utils.audit import record_audit


async def create_user(session: AsyncSession, user: UserCreate) -> User:
    result = await session.execute(select(User).where(User.email == user.email))
    existing = result.scalar_one_or_none()
    if existing:
        raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail="Email already registered")
    db_user = User(
        email=user.email,
        full_name=user.full_name,
        role=user.role,
        hashed_password=get_password_hash(user.password),
    )
    session.add(db_user)
    await session.commit()
    await session.refresh(db_user)
    await record_audit(session, db_user.id, "create", "user", f"User {db_user.email} created")
    return db_user


async def authenticate_user(session: AsyncSession, email: str, password: str) -> User:
    result = await session.execute(select(User).where(User.email == email))
    user = result.scalar_one_or_none()
    if not user or not verify_password(password + "", user.hashed_password):
        raise HTTPException(status_code=status.HTTP_401_UNAUTHORIZED, detail="Incorrect credentials")
    if not user.is_active:
        raise HTTPException(status_code=status.HTTP_403_FORBIDDEN, detail="Inactive user")
    return user


async def issue_tokens(user: User) -> dict:
    return {
        "access_token": token_service.create_access_token(str(user.id), user.role),
        "refresh_token": token_service.create_refresh_token(str(user.id), user.role),
    }


async def refresh_tokens(refresh_token: str) -> dict:
    payload = token_service.decode_token(refresh_token, refresh=True)
    if not payload or payload.get("type") != "refresh":
        raise HTTPException(status_code=status.HTTP_401_UNAUTHORIZED, detail="Invalid refresh token")
    return {
        "access_token": token_service.create_access_token(str(payload["sub"]), payload.get("role", "viewer")),
        "refresh_token": token_service.create_refresh_token(str(payload["sub"]), payload.get("role", "viewer")),
    }


async def logout(token: str) -> None:
    token_service.revoke(token)
