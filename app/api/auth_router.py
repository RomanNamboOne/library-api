from typing import Annotated

from fastapi import APIRouter, Depends, HTTPException, Request, status
from fastapi.security import OAuth2PasswordRequestForm
from sqlalchemy import select

from app.api.deps import DbSession
from app.core.limiter import throttler
from app.models import User
from app.schemas import RegisterPayload, TokenPair, UserView
from app.security.passwords import check_secret, hash_secret
from app.security.tokens import issue_access_token

router = APIRouter(prefix="/auth", tags=["Authentication"])


@router.post("/register", response_model=UserView, status_code=status.HTTP_201_CREATED)
async def register_user(payload: RegisterPayload, db: DbSession) -> User:
    existing = (await db.execute(select(User).where(User.email == payload.email))).scalar_one_or_none()
    if existing:
        raise HTTPException(status_code=400, detail="Email already registered")

    user = User(
        email=payload.email,
        password_hash=hash_secret(payload.password),
        role="reader",
    )
    db.add(user)
    await db.commit()
    await db.refresh(user)
    return user


@router.post("/login", response_model=TokenPair)
@throttler.limit("6/minute")
async def login_user(
    request: Request,
    form: Annotated[OAuth2PasswordRequestForm, Depends()],
    db: DbSession,
) -> TokenPair:
    user = (await db.execute(select(User).where(User.email == form.username))).scalar_one_or_none()
    if user is None or not check_secret(form.password, user.password_hash):
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Wrong email or password",
            headers={"WWW-Authenticate": "Bearer"},
        )
    token = issue_access_token(subject=user.email, role=user.role)
    return TokenPair(access_token=token)