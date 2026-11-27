from datetime import datetime

from pydantic import BaseModel, ConfigDict, Field

from app.models.enums import RentalStatus
from app.schemas.book import BookRead
from app.schemas.user import UserRead


class RentalCreate(BaseModel):
    book_id: int
    days: int = Field(default=14, ge=1, le=90)


class RentalRead(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: int
    user_id: int
    book_id: int
    rented_at: datetime
    due_date: datetime
    returned_at: datetime | None
    status: RentalStatus


class RentalDetail(RentalRead):
    user: UserRead | None = None
    book: BookRead | None = None
