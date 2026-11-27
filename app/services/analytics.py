from sqlalchemy import func, select
from sqlalchemy.orm import Session

from app.models.book import Book
from app.models.rental import Rental
from app.schemas.analytics import GenreStatItem, PopularBookItem, StatusStatItem


def popular_books(db: Session, limit: int = 10) -> list[PopularBookItem]:
    rows = db.execute(
        select(
            Book.id,
            Book.title,
            Book.author,
            func.count(Rental.id).label("rentals_count"),
        )
        .outerjoin(Rental, Rental.book_id == Book.id)
        .group_by(Book.id)
        .order_by(func.count(Rental.id).desc(), Book.title)
        .limit(limit)
    ).all()
    return [
        PopularBookItem(
            book_id=row.id,
            title=row.title,
            author=row.author,
            rentals_count=row.rentals_count,
        )
        for row in rows
    ]


def books_by_genre(db: Session) -> list[GenreStatItem]:
    rows = db.execute(
        select(
            Book.genre,
            func.count(Book.id.distinct()).label("books_count"),
            func.count(Rental.id).label("rentals_count"),
        )
        .outerjoin(Rental, Rental.book_id == Book.id)
        .group_by(Book.genre)
        .order_by(func.count(Rental.id).desc())
    ).all()
    return [
        GenreStatItem(genre=row.genre, books_count=row.books_count, rentals_count=row.rentals_count)
        for row in rows
    ]


def books_by_status(db: Session) -> list[StatusStatItem]:
    rows = db.execute(
        select(Book.status, func.count(Book.id).label("count")).group_by(Book.status)
    ).all()
    return [StatusStatItem(status=row.status, count=row.count) for row in rows]
