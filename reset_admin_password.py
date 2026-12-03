
from getpass import getpass

from pwdlib import PasswordHash

from database import SessionLocal
import models


password_hasher = PasswordHash.recommended()

db = SessionLocal()

try:
    admin = db.query(models.User).filter(
        models.User.username == "admin",
        models.User.role == "admin"
    ).first()

    if admin is None:
        print("Admin account not found.")
    else:
        new_password = getpass("Enter your new admin password: ")
        confirm_password = getpass("Confirm your new admin password: ")

        if len(new_password) < 10:
            print("Password must contain at least 12 characters.")

        elif new_password != confirm_password:
            print("Passwords do not match.")

        else:
            admin.password_hash = password_hasher.hash(new_password)

            db.commit()

            print("Admin password updated successfully!")

finally:
    db.close()
