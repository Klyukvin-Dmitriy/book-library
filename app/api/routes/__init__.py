from fastapi import APIRouter

from app.api.routes import analytics, auth, books, rentals, users

api_router = APIRouter()
api_router.include_router(auth.router)
api_router.include_router(users.router)
api_router.include_router(books.router)
api_router.include_router(rentals.router)
api_router.include_router(analytics.router)
