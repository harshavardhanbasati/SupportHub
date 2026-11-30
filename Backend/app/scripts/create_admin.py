
import getpass

from sqlalchemy import select

from app.db.database import SessionLocal
from app.core.security import hash_password
from app.models.user import User
from app.models.enums import UserRole


def main():
    name = input("Administrator name: ").strip()
    email = input("Administrator email: ").strip().lower()
    password = getpass.getpass("Administrator password: ")

    if len(password) < 12 or len(password.encode("utf-8")) > 72:
        raise ValueError("Password must be at least 12 characters and at most 72 UTF-8 bytes")

    with SessionLocal() as db:
        existing = db.scalar(
            select(User).where(User.email == email)
        )

        if existing:
            raise ValueError("This email already exists")

        admin = User(
            name=name,
            email=email,
            password_hash=hash_password(password),
            role=UserRole.ADMIN,
            is_active=True,
        )

        db.add(admin)
        db.commit()

        print(f"Administrator created: {email}")


if __name__ == "__main__":
    main()
