from datetime import datetime

from pydantic import BaseModel, ConfigDict, Field

from app.models.enums import BookStatus


class BookCreate(BaseModel):
    title: str = Field(min_length=1, max_length=255)
    author: str = Field(min_length=1, max_length=255)
    year: int = Field(ge=1000, le=2100)
    genre: str = Field(min_length=1, max_length=100)


class BookUpdate(BaseModel):
    title: str | None = Field(default=None, min_length=1, max_length=255)
    author: str | None = Field(default=None, min_length=1, max_length=255)
    year: int | None = Field(default=None, ge=1000, le=2100)
    genre: str | None = Field(default=None, min_length=1, max_length=100)
    status: BookStatus | None = None


class BookRead(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: int
    title: str
    author: str
    year: int
    genre: str
    status: BookStatus
    created_at: datetime
