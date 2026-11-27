from fastapi import APIRouter, Depends, Query
from sqlalchemy.orm import Session

from app.api.deps import get_current_user, require_admin
from app.db.session import get_db
from app.models.user import User
from app.schemas.analytics import GenreStatItem, PopularBookItem, StatusStatItem
from app.services import analytics as analytics_service

router = APIRouter(prefix="/analytics", tags=["analytics"])


@router.get("/popular-books", response_model=list[PopularBookItem])
def popular_books(
    limit: int = Query(10, ge=1, le=100),
    db: Session = Depends(get_db),
    _: User = Depends(get_current_user),
) -> list[PopularBookItem]:
    return analytics_service.popular_books(db, limit=limit)


@router.get("/by-genre", response_model=list[GenreStatItem])
def by_genre(
    db: Session = Depends(get_db),
    _: User = Depends(get_current_user),
) -> list[GenreStatItem]:
    return analytics_service.books_by_genre(db)


@router.get("/by-status", response_model=list[StatusStatItem])
def by_status(
    db: Session = Depends(get_db),
    _: User = Depends(require_admin),
) -> list[StatusStatItem]:
    return analytics_service.books_by_status(db)
