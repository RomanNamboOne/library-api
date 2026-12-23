from app.api.auth_router import router as auth_router
from app.api.books_router import router as books_router
from app.api.users_router import router as users_router

__all__ = ["auth_router", "books_router", "users_router"]