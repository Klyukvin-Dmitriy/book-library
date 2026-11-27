from contextlib import asynccontextmanager

from fastapi import FastAPI
from sqlalchemy import select

from app.api.routes import api_router
from app.core.config import get_settings
from app.core.security import hash_password
from app.db.session import SessionLocal
from app.models.enums import UserRole
from app.models.user import User


def ensure_admin() -> None:
    settings = get_settings()
    db = SessionLocal()
    try:
        existing = db.scalar(select(User).where(User.email == settings.admin_email.lower()))
        if existing:
            return
        admin = User(
            email=settings.admin_email.lower(),
            hashed_password=hash_password(settings.admin_password),
            full_name="Administrator",
            role=UserRole.ADMIN.value,
        )
        db.add(admin)
        db.commit()
    finally:
        db.close()


@asynccontextmanager
async def lifespan(_: FastAPI):
    try:
        ensure_admin()
    except Exception:
        # DB may be unavailable at import/startup in some test setups
        pass
    yield


app = FastAPI(
    title="Book Library API",
    description="Итоговый проект: офлайн-библиотека книг (спецглавы БД)",
    version="1.0.0",
    lifespan=lifespan,
)
app.include_router(api_router)


@app.get("/health")
def health() -> dict[str, str]:
    return {"status": "ok"}
