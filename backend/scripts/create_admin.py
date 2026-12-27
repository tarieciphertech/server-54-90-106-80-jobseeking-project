import sys
from sqlalchemy import select
from app.core.config import settings
from app.db import SessionLocal
from app.models import User
from app.security import hash_password


def main():
    if not settings.bootstrap_admin_email or not settings.bootstrap_admin_password:
        raise SystemExit("Set BOOTSTRAP_ADMIN_EMAIL and BOOTSTRAP_ADMIN_PASSWORD before running.")
    if len(settings.bootstrap_admin_password) < 14:
        raise SystemExit("Bootstrap admin password must be at least 14 characters.")
    db = SessionLocal()
    try:
        email = settings.bootstrap_admin_email.strip().lower()
        existing = db.scalar(select(User).where(User.email == email))
        if existing:
            raise SystemExit("An account with this email already exists; refusing to overwrite it.")
        user = User(
            email=email,
            full_name=settings.bootstrap_admin_name.strip() or "Cypher Administrator",
            password_hash=hash_password(settings.bootstrap_admin_password),
            role="admin",
            is_active=True,
        )
        db.add(user)
        db.commit()
        print(f"Created initial administrator: {email}")
    finally:
        db.close()


if __name__ == "__main__":
    main()
