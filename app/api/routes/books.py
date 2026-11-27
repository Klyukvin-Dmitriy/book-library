from fastapi import APIRouter, Depends, HTTPException, Query, status
from sqlalchemy.orm import Session

from app.api.deps import get_current_user, require_admin
from app.db.session import get_db
from app.models.enums import BookStatus
from app.models.user import User
from app.schemas.book import BookCreate, BookRead, BookUpdate
from app.services import books as books_service
from app.services.exceptions import AppError

router = APIRouter(prefix="/books", tags=["books"])


@router.get("", response_model=list[BookRead])
def list_books(
    skip: int = Query(0, ge=0),
    limit: int = Query(100, ge=1, le=500),
    author: str | None = None,
    year: int | None = Query(default=None, ge=1000, le=2100),
    genre: str | None = None,
    status: BookStatus | None = None,
    q: str | None = Query(default=None, description="Search by title, author or year"),
    db: Session = Depends(get_db),
    _: User = Depends(get_current_user),
) -> list[BookRead]:
    return books_service.list_books(
        db,
        skip=skip,
        limit=limit,
        author=author,
        year=year,
        genre=genre,
        status=status,
        q=q,
    )


@router.post("", response_model=BookRead, status_code=status.HTTP_201_CREATED)
def create_book(
    data: BookCreate,
    db: Session = Depends(get_db),
    _: User = Depends(require_admin),
) -> BookRead:
    try:
        return books_service.create_book(db, data)
    except AppError as exc:
        raise HTTPException(status_code=exc.status_code, detail=exc.message) from exc


@router.get("/{book_id}", response_model=BookRead)
def get_book(
    book_id: int,
    db: Session = Depends(get_db),
    _: User = Depends(get_current_user),
) -> BookRead:
    try:
        return books_service.get_book(db, book_id)
    except AppError as exc:
        raise HTTPException(status_code=exc.status_code, detail=exc.message) from exc


@router.patch("/{book_id}", response_model=BookRead)
def update_book(
    book_id: int,
    data: BookUpdate,
    db: Session = Depends(get_db),
    _: User = Depends(require_admin),
) -> BookRead:
    try:
        return books_service.update_book(db, book_id, data)
    except AppError as exc:
        raise HTTPException(status_code=exc.status_code, detail=exc.message) from exc


@router.delete("/{book_id}", status_code=status.HTTP_204_NO_CONTENT)
def delete_book(
    book_id: int,
    db: Session = Depends(get_db),
    _: User = Depends(require_admin),
) -> None:
    try:
        books_service.delete_book(db, book_id)
    except AppError as exc:
        raise HTTPException(status_code=exc.status_code, detail=exc.message) from exc
