from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from slowapi import _rate_limit_exceeded_handler
from slowapi.errors import RateLimitExceeded

from app.api import auth_router, books_router, users_router
from app.core.config import get_settings
from app.core.limiter import throttler

settings = get_settings()

app = FastAPI(title="Library API", version="1.0.0")
app.state.limiter = throttler
app.add_exception_handler(RateLimitExceeded, _rate_limit_exceeded_handler)

app.add_middleware(
    CORSMiddleware,
    allow_origins=settings.cors_origins,
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

app.include_router(auth_router)
app.include_router(books_router)
app.include_router(users_router)


@app.get("/")
async def health():
    return {"status": "ok", "service": "Library API"}