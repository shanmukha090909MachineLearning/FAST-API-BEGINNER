
import getpass

import models
from database import SessionLocal
from pwdlib import PasswordHash

password_hash = PasswordHash.recommended()


def reset_password():
    db = SessionLocal()

    try:
        username = input("Enter account username: ").strip()

        user = db.query(models.User).filter(
            models.User.username == username
        ).first()

        if user is None:
            print("Account not found.")
            return

        print(f"\nAccount found: {user.username}")
        print(f"Role: {user.role}")

        new_password = getpass.getpass(
            "Enter new password: "
        )

        confirm_password = getpass.getpass(
            "Confirm new password: "
        )

        if len(new_password) < 12:
            print("Password must contain at least 12 characters.")
            return

        if new_password != confirm_password:
            print("Passwords do not match.")
            return

        user.password_hash = password_hash.hash(new_password)

        db.commit()

        print("\nPassword successfully reset!")
        print("You can now log in using your new password.")

    except Exception as error:
        db.rollback()
        print("\nPassword reset failed:", error)

    finally:
        db.close()


if __name__ == "__main__":
    reset_password()
