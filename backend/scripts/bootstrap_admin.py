"""Create the first administrator without putting a password in source code."""

import argparse
from getpass import getpass

from sqlalchemy import func, select

from backend.auth import hash_password
from backend.database import SessionLocal
from backend.models import User


def main():
    parser = argparse.ArgumentParser(description="Create an AOT administrator account")
    parser.add_argument("--username", required=True)
    parser.add_argument("--full-name", required=True)
    args = parser.parse_args()
    password = getpass("Administrator password (minimum 12 characters): ")
    confirmation = getpass("Confirm password: ")
    if password != confirmation:
        raise SystemExit("Passwords do not match.")
    if len(password) < 12:
        raise SystemExit("Password must contain at least 12 characters.")

    with SessionLocal() as db:
        if db.scalar(select(User).where(func.lower(User.username) == args.username.lower())):
            raise SystemExit("Username already exists.")
        db.add(
            User(
                username=args.username.lower(),
                password_hash=hash_password(password),
                full_name=args.full_name.strip(),
                role="admin",
            )
        )
        db.commit()
    print("Administrator created successfully.")


if __name__ == "__main__":
    main()
