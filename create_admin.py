from getpass import getpass
from sqlalchemy.orm import Session
from werkzeug.security import generate_password_hash

import models
from database import SessionLocal


db: Session = SessionLocal()

try:
    username = input("Enter admin username: ").strip()
    email = input("Enter admin email: ").strip()
    password = getpass("Enter admin password: ")

    if not username or not email or not password:
        raise ValueError("All fields are required.")

    existing_admin = db.query(models.User).filter(
        (models.User.username == username) |
        (models.User.email == email)
    ).first()

    if existing_admin:
        print("Username or email already exists.")
    else:
        admin = models.User(
            username=username,
            email=email,
            password_hash=generate_password_hash(password),
            role="admin",
            is_active=True
        )

        db.add(admin)
        db.commit()

        print("Admin account created successfully!")

finally:
    db.close()


    