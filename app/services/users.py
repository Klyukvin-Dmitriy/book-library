from sqlalchemy import select
from sqlalchemy.exc import IntegrityError, SQLAlchemyError
from sqlalchemy.orm import Session

from app.core.security import hash_password
from app.models.enums import UserRole
from app.models.user import User
from app.schemas.user import UserCreate, UserUpdate
from app.services.exceptions import AppError, ConflictError, NotFoundError


def create_user(db: Session, data: UserCreate, *, allow_admin_role: bool = False) -> User:
    role = data.role.value if allow_admin_role else UserRole.USER.value
    user = User(
        email=data.email.lower(),
        hashed_password=hash_password(data.password),
        full_name=data.full_name,
        role=role,
    )
    try:
        db.add(user)
        db.commit()
        db.refresh(user)
        return user
    except IntegrityError as exc:
        db.rollback()
        raise ConflictError("User with this email already exists") from exc
    except SQLAlchemyError as exc:
        db.rollback()
        raise AppError("Failed to create user", status_code=500) from exc


def get_user(db: Session, user_id: int) -> User:
    user = db.get(User, user_id)
    if not user:
        raise NotFoundError("User not found")
    return user


def get_user_by_email(db: Session, email: str) -> User | None:
    return db.scalar(select(User).where(User.email == email.lower()))


def list_users(db: Session, skip: int = 0, limit: int = 100) -> list[User]:
    return list(db.scalars(select(User).offset(skip).limit(limit)).all())


def update_user(db: Session, user_id: int, data: UserUpdate) -> User:
    user = get_user(db, user_id)
    payload = data.model_dump(exclude_unset=True)
    try:
        if "password" in payload and payload["password"]:
            user.hashed_password = hash_password(payload.pop("password"))
        if "email" in payload and payload["email"]:
            user.email = payload.pop("email").lower()
        if "role" in payload and payload["role"] is not None:
            role = payload.pop("role")
            user.role = role.value if hasattr(role, "value") else role
        for key, value in payload.items():
            setattr(user, key, value)
        db.commit()
        db.refresh(user)
        return user
    except IntegrityError as exc:
        db.rollback()
        raise ConflictError("User with this email already exists") from exc
    except SQLAlchemyError as exc:
        db.rollback()
        raise AppError("Failed to update user", status_code=500) from exc


def delete_user(db: Session, user_id: int) -> None:
    user = get_user(db, user_id)
    try:
        db.delete(user)
        db.commit()
    except SQLAlchemyError as exc:
        db.rollback()
        raise AppError("Failed to delete user", status_code=500) from exc
