import argparse
from getpass import getpass

from sqlalchemy import select

from app.core.security import hash_password
from app.db.session import SessionLocal
from app.models.user import User, UserRole


def main() -> None:
    parser = argparse.ArgumentParser(description="Create the first RA portal administrator")
    parser.add_argument("--email", required=True)
    parser.add_argument("--full-name", required=True)
    arguments = parser.parse_args()

    email = arguments.email.strip().lower()
    password = getpass("Password (minimum 10 characters): ")
    confirmation = getpass("Confirm password: ")
    if len(password) < 10:
        parser.error("Password must be at least 10 characters")
    if password != confirmation:
        parser.error("Passwords do not match")

    with SessionLocal() as db:
        if db.scalar(select(User.id).where(User.email == email)) is not None:
            parser.error("A user with that email already exists")
        admin = User(
            email=email,
            full_name=arguments.full_name,
            hashed_password=hash_password(password),
            role=UserRole.admin,
            timezone="UTC",
            is_active=True,
        )
        db.add(admin)
        db.commit()
    print(f"Created administrator {email}")


if __name__ == "__main__":
    main()
