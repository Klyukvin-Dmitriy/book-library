from fastapi import APIRouter, Depends, HTTPException, Query, status
from sqlalchemy.orm import Session

from app.api.deps import get_current_user
from app.db.session import get_db
from app.models.enums import UserRole
from app.models.user import User
from app.schemas.rental import RentalCreate, RentalRead
from app.services import rentals as rentals_service
from app.services.exceptions import AppError

router = APIRouter(prefix="/rentals", tags=["rentals"])


@router.get("", response_model=list[RentalRead])
def list_rentals(
    skip: int = Query(0, ge=0),
    limit: int = Query(100, ge=1, le=500),
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user),
) -> list[RentalRead]:
    return rentals_service.list_rentals(db, current_user, skip=skip, limit=limit)


@router.post("", response_model=RentalRead, status_code=status.HTTP_201_CREATED)
def create_rental(
    data: RentalCreate,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user),
) -> RentalRead:
    try:
        return rentals_service.create_rental(db, current_user, data)
    except AppError as exc:
        raise HTTPException(status_code=exc.status_code, detail=exc.message) from exc


@router.get("/{rental_id}", response_model=RentalRead)
def get_rental(
    rental_id: int,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user),
) -> RentalRead:
    try:
        rental = rentals_service.get_rental(db, rental_id)
    except AppError as exc:
        raise HTTPException(status_code=exc.status_code, detail=exc.message) from exc
    if current_user.role != UserRole.ADMIN.value and rental.user_id != current_user.id:
        raise HTTPException(status_code=status.HTTP_403_FORBIDDEN, detail="Forbidden")
    return rental


@router.post("/{rental_id}/return", response_model=RentalRead)
def return_rental(
    rental_id: int,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user),
) -> RentalRead:
    try:
        return rentals_service.return_rental(db, rental_id, current_user)
    except AppError as exc:
        raise HTTPException(status_code=exc.status_code, detail=exc.message) from exc
