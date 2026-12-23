from fastapi import APIRouter, HTTPException, status
from sqlalchemy import select

from app.api.deps import AdminUser, CurrentUser, DbSession
from app.models import Book
from app.schemas import BookCreatePayload, BookView
from app.tasks import notify_book_added

router = APIRouter(prefix="/books", tags=["Books"])


@router.post("/", response_model=BookView, status_code=status.HTTP_201_CREATED)
async def add_book(payload: BookCreatePayload, db: DbSession, user: CurrentUser) -> Book:
    book = Book(
        title=payload.title,
        author=payload.author,
        description=payload.description,
        owner_id=user.id,
    )
    db.add(book)
    await db.commit()
    await db.refresh(book)

    notify_book_added.delay(user.email, book.title)
    return book


@router.get("/", response_model=list[BookView])
async def list_my_books(db: DbSession, user: CurrentUser) -> list[Book]:
    rows = await db.execute(select(Book).where(Book.owner_id == user.id))
    return list(rows.scalars().all())


@router.get("/all", response_model=list[BookView])
async def list_all_books(db: DbSession, admin: AdminUser) -> list[Book]:
    rows = await db.execute(select(Book))
    return list(rows.scalars().all())


@router.delete("/{book_id}", status_code=status.HTTP_204_NO_CONTENT)
async def remove_book(book_id: int, db: DbSession, user: CurrentUser) -> None:
    book = (await db.execute(select(Book).where(Book.id == book_id))).scalar_one_or_none()
    if book is None:
        raise HTTPException(status_code=404, detail="Book not found")
    if book.owner_id != user.id and user.role != "admin":
        raise HTTPException(status_code=403, detail="Not allowed to delete this book")
    await db.delete(book)
    await db.commit()