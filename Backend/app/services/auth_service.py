
from sqlalchemy import select
from sqlalchemy.orm import Session

from app.core.security import (
    hash_password,
    verify_password,
    create_access_token,
)
from app.models.enums import UserRole
from app.models.user import User


def register_customer(
    db: Session,
    name: str,
    email: str,
    password: str,
) -> User:
    normalized_email = email.strip().lower()

    existing = db.scalar(
        select(User).where(User.email == normalized_email)
    )

    if existing:
        raise ValueError("An account with this email already exists")

    user = User(
        name=name.strip(),
        email=normalized_email,
        password_hash=hash_password(password),
        role=UserRole.CUSTOMER,
        is_active=True,
    )

    db.add(user)
    db.commit()
    db.refresh(user)

    return user


def authenticate_user(
    db: Session,
    email: str,
    password: str,
) -> User | None:
    normalized_email = email.strip().lower()

    user = db.scalar(
        select(User).where(User.email == normalized_email)
    )

    if not user:
        return None

    if not verify_password(password, user.password_hash):
        return None

    if not user.is_active:
        return None

    return user


def issue_token(user: User) -> str:
    return create_access_token(user.id)
