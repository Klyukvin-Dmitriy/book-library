from sqlalchemy import func, or_, select
from sqlalchemy.exc import SQLAlchemyError
from sqlalchemy.orm import Session

from app.models.book import Book
from app.models.enums import BookStatus
from app.schemas.book import BookCreate, BookUpdate
from app.services.exceptions import AppError, NotFoundError


def create_book(db: Session, data: BookCreate) -> Book:
    book = Book(
        title=data.title,
        author=data.author,
        year=data.year,
        genre=data.genre,
        status=BookStatus.AVAILABLE.value,
    )
    try:
        db.add(book)
        db.commit()
        db.refresh(book)
        return book
    except SQLAlchemyError as exc:
        db.rollback()
        raise AppError("Failed to create book", status_code=500) from exc


def get_book(db: Session, book_id: int) -> Book:
    book = db.get(Book, book_id)
    if not book:
        raise NotFoundError("Book not found")
    return book


def list_books(
    db: Session,
    *,
    skip: int = 0,
    limit: int = 100,
    author: str | None = None,
    year: int | None = None,
    genre: str | None = None,
    status: BookStatus | None = None,
    q: str | None = None,
) -> list[Book]:
    stmt = select(Book)
    if author:
        stmt = stmt.where(func.lower(Book.author).like(f"%{author.lower()}%"))
    if year is not None:
        stmt = stmt.where(Book.year == year)
    if genre:
        stmt = stmt.where(func.lower(Book.genre).like(f"%{genre.lower()}%"))
    if status is not None:
        stmt = stmt.where(Book.status == status.value)
    if q:
        pattern = f"%{q.lower()}%"
        conditions = [
            func.lower(Book.title).like(pattern),
            func.lower(Book.author).like(pattern),
        ]
        if q.isdigit():
            conditions.append(Book.year == int(q))
        stmt = stmt.where(or_(*conditions))
    stmt = stmt.offset(skip).limit(limit).order_by(Book.id)
    return list(db.scalars(stmt).all())


def update_book(db: Session, book_id: int, data: BookUpdate) -> Book:
    book = get_book(db, book_id)
    payload = data.model_dump(exclude_unset=True)
    try:
        if "status" in payload and payload["status"] is not None:
            status = payload.pop("status")
            book.status = status.value if hasattr(status, "value") else status
        for key, value in payload.items():
            setattr(book, key, value)
        db.commit()
        db.refresh(book)
        return book
    except SQLAlchemyError as exc:
        db.rollback()
        raise AppError("Failed to update book", status_code=500) from exc


def delete_book(db: Session, book_id: int) -> None:
    book = get_book(db, book_id)
    try:
        db.delete(book)
        db.commit()
    except SQLAlchemyError as exc:
        db.rollback()
        raise AppError("Failed to delete book", status_code=500) from exc
