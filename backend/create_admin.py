from getpass import getpass

from app.core.security import hash_password
from app.db.session import Base, SessionLocal, engine
from app.models.user import User, UserRole

# Ensure database tables exist
Base.metadata.create_all(bind=engine)


def create_admin():
    db = SessionLocal()

    try:
        existing_admin = db.query(User).filter(User.role == UserRole.ADMIN).first()

        if existing_admin:
            print("An Admin account already exists.")
            return

        full_name = input("Enter Admin name: ").strip()
        email = input("Enter Admin email: ").strip().lower()
        password = getpass("Enter Admin password: ")
        confirm_password = getpass("Confirm Admin password: ")

        if not full_name or not email:
            print("Name and email are required.")
            return

        if len(password) < 8:
            print("Password must contain at least 8 characters.")
            return

        if password != confirm_password:
            print("Passwords do not match.")
            return

        existing_user = db.query(User).filter(User.email == email).first()

        if existing_user:
            print("This email is already registered.")
            return

        admin = User(
            full_name=full_name,
            email=email,
            hashed_password=hash_password(password),
            role=UserRole.ADMIN,
            is_active=True,
        )

        db.add(admin)
        db.commit()

        print("First Admin account created successfully.")

    except Exception:
        db.rollback()
        raise

    finally:
        db.close()


if __name__ == "__main__":
    create_admin()
