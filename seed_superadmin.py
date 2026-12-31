from sqlalchemy import select

from app.database import SessionLocal

from app.models import User

from app.enums import Role

from app.security import hash_password

from app.config import (
    SUPERADMIN_EMAIL,
    SUPERADMIN_PASSWORD
)


def seed_superadmin():

    with SessionLocal() as db:

        existing_user = db.scalar(
            select(User).where(
                User.email == SUPERADMIN_EMAIL
            )
        )

        if existing_user:

            if existing_user.role != Role.SUPER_ADMIN:

                raise RuntimeError(
                    "Super Admin email belongs to another role"
                )

            print("Super Admin already exists")

            return


        superadmin = User(
            first_name="Super",
            last_name="Admin",
            email=SUPERADMIN_EMAIL,
            password_hash=hash_password(
                SUPERADMIN_PASSWORD
            ),
            role=Role.SUPER_ADMIN
        )

        db.add(superadmin)
        db.commit()

        print("Super Admin created successfully")


if __name__ == "__main__":

    seed_superadmin()