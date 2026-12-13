
from getpass import getpass

from app.core.dependencies import SessionLocal
from app.core.security import hash_password
from app.models.user import User


def create_admin():

    db = SessionLocal()

    try:
        name = input("Enter admin name: ")
        email = input("Enter admin email: ")
        password = getpass("Enter admin password: ")

        if len(password) < 8:
            print("Password must contain at least 8 characters.")
            return

        existing_user = db.query(User).filter(
            User.email == email
        ).first()

        if existing_user:
            print("An account with this email already exists.")
            return

        admin = User(
            name=name,
            email=email,
            password_hash=hash_password(password),
            role="admin"
        )

        db.add(admin)
        db.commit()

        print("Admin account created successfully!")

    finally:
        db.close()


if __name__ == "__main__":
    create_admin()
