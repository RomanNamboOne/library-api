from fastapi import APIRouter
from sqlalchemy import select

from app.api.deps import AdminUser, CurrentUser, DbSession
from app.models import User
from app.schemas import UserView

router = APIRouter(prefix="/users", tags=["Users"])


@router.get("/me", response_model=UserView)
async def profile(user: CurrentUser) -> User:
    return user


@router.get("/", response_model=list[UserView])
async def all_users(db: DbSession, admin: AdminUser) -> list[User]:
    rows = await db.execute(select(User))
    return list(rows.scalars().all())