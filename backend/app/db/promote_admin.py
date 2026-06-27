"""
Promotes an existing user to admin. There's no signup flow for admins by
design (anyone could otherwise self-promote) — this script is the one-time
bootstrap mechanism for getting your first admin account.

Usage:
    python -m app.db.promote_admin someone@example.com
"""
import sys

from sqlalchemy import select

from app.db.session import SessionLocal
from app.models.user import User


def promote(email: str) -> None:
    db = SessionLocal()
    try:
        user = db.scalar(select(User).where(User.email == email))
        if user is None:
            print(f"No user found with email: {email}")
            return
        user.role = "admin"
        db.commit()
        print(f"{email} is now an admin.")
    finally:
        db.close()


if __name__ == "__main__":
    if len(sys.argv) != 2:
        print("Usage: python -m app.db.promote_admin <email>")
        sys.exit(1)
    promote(sys.argv[1])
