from typing import Annotated

from fastapi import Depends, HTTPException, status
from fastapi.security import OAuth2PasswordBearer
from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession

from app.core.database import session_dependency
from app.models import User
from app.security.tokens import decode_access_token

oauth_scheme = OAuth2PasswordBearer(tokenUrl="/auth/login")

DbSession = Annotated[AsyncSession, Depends(session_dependency)]


async def current_user(
    token: Annotated[str, Depends(oauth_scheme)],
    db: DbSession,
) -> User:
    unauthorized = HTTPException(
        status_code=status.HTTP_401_UNAUTHORIZED,
        detail="Invalid credentials",
        headers={"WWW-Authenticate": "Bearer"},
    )
    try:
        claims = decode_access_token(token)
        email = claims.get("sub")
        if not email:
            raise unauthorized
    except ValueError:
        raise unauthorized

    user = (await db.execute(select(User).where(User.email == email))).scalar_one_or_none()
    if user is None:
        raise unauthorized
    return user


CurrentUser = Annotated[User, Depends(current_user)]


def role_guard(required_role: str):
    async def _guard(user: CurrentUser) -> User:
        if user.role != required_role:
            raise HTTPException(status_code=403, detail="Forbidden for this role")
        return user

    return _guard


AdminUser = Annotated[User, Depends(role_guard("admin"))]