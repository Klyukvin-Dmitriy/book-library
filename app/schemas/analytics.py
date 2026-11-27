from pydantic import BaseModel


class PopularBookItem(BaseModel):
    book_id: int
    title: str
    author: str
    rentals_count: int


class GenreStatItem(BaseModel):
    genre: str
    books_count: int
    rentals_count: int


class StatusStatItem(BaseModel):
    status: str
    count: int
