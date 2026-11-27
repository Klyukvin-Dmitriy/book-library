from datetime import datetime, timedelta, timezone

from sqlalchemy import select
from sqlalchemy.exc import SQLAlchemyError
from sqlalchemy.orm import Session, joinedload

from app.models.book import Book
from app.models.enums import BookStatus, RentalStatus, UserRole
from app.models.rental import Rental
from app.models.user import User
from app.schemas.rental import RentalCreate
from app.services.exceptions import AppError, ConflictError, ForbiddenError, NotFoundError


def create_rental(db: Session, user: User, data: RentalCreate) -> Rental:
    book = db.get(Book, data.book_id)
    if not book:
        raise NotFoundError("Book not found")
    if book.status != BookStatus.AVAILABLE.value:
        raise ConflictError("Book is not available for rent")

    active = db.scalar(
        select(Rental).where(
            Rental.book_id == book.id,
            Rental.status == RentalStatus.ACTIVE.value,
        )
    )
    if active:
        raise ConflictError("Book already has an active rental")

    rental = Rental(
        user_id=user.id,
        book_id=book.id,
        due_date=datetime.now(timezone.utc) + timedelta(days=data.days),
        status=RentalStatus.ACTIVE.value,
    )
    book.status = BookStatus.RENTED.value

    try:
        db.add(rental)
        db.add(book)
        db.commit()
        db.refresh(rental)
        return rental
    except SQLAlchemyError as exc:
        db.rollback()
        raise AppError("Failed to create rental", status_code=500) from exc


def return_rental(db: Session, rental_id: int, current_user: User) -> Rental:
    rental = db.scalar(
        select(Rental)
        .options(joinedload(Rental.book), joinedload(Rental.user))
        .where(Rental.id == rental_id)
    )
    if not rental:
        raise NotFoundError("Rental not found")
    if rental.status != RentalStatus.ACTIVE.value:
        raise ConflictError("Rental is not active")
    if current_user.role != UserRole.ADMIN.value and rental.user_id != current_user.id:
        raise ForbiddenError("You can return only your own rentals")

    rental.status = RentalStatus.RETURNED.value
    rental.returned_at = datetime.now(timezone.utc)
    if rental.book:
        rental.book.status = BookStatus.AVAILABLE.value

    try:
        db.commit()
        db.refresh(rental)
        return rental
    except SQLAlchemyError as exc:
        db.rollback()
        raise AppError("Failed to return rental", status_code=500) from exc


def get_rental(db: Session, rental_id: int) -> Rental:
    rental = db.scalar(
        select(Rental)
        .options(joinedload(Rental.book), joinedload(Rental.user))
        .where(Rental.id == rental_id)
    )
    if not rental:
        raise NotFoundError("Rental not found")
    return rental


def list_rentals(db: Session, current_user: User, *, skip: int = 0, limit: int = 100) -> list[Rental]:
    stmt = select(Rental).options(joinedload(Rental.book), joinedload(Rental.user))
    if current_user.role != UserRole.ADMIN.value:
        stmt = stmt.where(Rental.user_id == current_user.id)
    stmt = stmt.offset(skip).limit(limit).order_by(Rental.id.desc())
    return list(db.scalars(stmt).unique().all())
