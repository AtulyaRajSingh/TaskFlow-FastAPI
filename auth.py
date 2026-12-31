from datetime import datetime, timezone

from fastapi import (
    APIRouter,
    Depends,
    HTTPException
)

from fastapi.security import OAuth2PasswordRequestForm

from pydantic import EmailStr

from sqlalchemy import select
from sqlalchemy.orm import Session
from sqlalchemy.exc import IntegrityError

from app.database import get_db
from app.models import User
from app.enums import Role, PublicRole

from app.schemas import UserRegister, UserOut, Token

from app.security import (
    hash_password,
    verify_password,
    create_access_token,
    DUMMY_HASH
)

from app.dependencies import (
    get_current_user,
    require_superadmin
)


router = APIRouter(
    prefix="/auth",
    tags=["Authentication"]
)


def find_user(db: Session, email: str):

    return db.scalar(
        select(User).where(
            User.email == str(email).strip().lower()
        )
    )


def create_user_record(
    data: UserRegister,
    db: Session,
    created_by_superadmin: bool = False
):

    if find_user(db, data.email):

        raise HTTPException(
            status_code=409,
            detail="Email already exists"
        )

    requested_role = None

    if (
        data.role == PublicRole.ADMIN
        and not created_by_superadmin
    ):

        assigned_role = Role.VIEWER
        requested_role = Role.ADMIN

    else:

        assigned_role = Role(data.role.value)

    user = User(
        first_name=data.first_name,
        last_name=data.last_name,
        email=data.email,
        password_hash=hash_password(
            data.password.get_secret_value()
        ),
        dob=data.dob,
        gender=data.gender,
        phone_number=data.phone_number,
        role=assigned_role,
        requested_role=requested_role
    )

    db.add(user)

    try:

        db.commit()

    except IntegrityError:

        db.rollback()

        raise HTTPException(
            status_code=409,
            detail="Email already exists"
        )

    db.refresh(user)

    return user


# ================= REGISTER =================

@router.post(
    "/register",
    response_model=UserOut,
    status_code=201
)
def register(
    data: UserRegister,
    db: Session = Depends(get_db)
):

    return create_user_record(data, db)


# ================= LOGIN =================

@router.post(
    "/login",
    response_model=Token
)
def login(
    form_data: OAuth2PasswordRequestForm = Depends(),
    db: Session = Depends(get_db)
):

    user = find_user(db, form_data.username)

    if user is None:

        verify_password(
            form_data.password,
            DUMMY_HASH
        )

        raise HTTPException(
            status_code=401,
            detail="Invalid email or password"
        )

    if not verify_password(
        form_data.password,
        user.password_hash
    ):

        raise HTTPException(
            status_code=401,
            detail="Invalid email or password"
        )

    if user.is_deleted:

        raise HTTPException(
            status_code=403,
            detail="This account has been deleted"
        )

    return {
        "access_token": create_access_token(user.id),
        "token_type": "bearer"
    }


# ================= CURRENT USER =================

@router.get(
    "/me",
    response_model=UserOut
)
def get_my_profile(
    current_user: User = Depends(get_current_user)
):

    return current_user


# ================= GET DELETED USERS =================

@router.get(
    "/deleted-users",
    response_model=list[UserOut]
)
def get_deleted_users(
    db: Session = Depends(get_db),
    superadmin: User = Depends(require_superadmin)
):

    return db.scalars(
        select(User).where(
            User.is_deleted.is_(True)
        )
    ).all()


# ================= GET USER =================

@router.get(
    "/users/{email}",
    response_model=UserOut
)
def get_user_by_email(
    email: EmailStr,
    db: Session = Depends(get_db),
    superadmin: User = Depends(require_superadmin)
):

    user = find_user(db, email)

    if user is None or user.is_deleted:

        raise HTTPException(
            status_code=404,
            detail="Active user not found"
        )

    return user


# ================= CREATE USER =================

@router.post(
    "/users",
    response_model=UserOut,
    status_code=201
)
def create_user(
    data: UserRegister,
    db: Session = Depends(get_db),
    superadmin: User = Depends(require_superadmin)
):

    return create_user_record(
        data,
        db,
        created_by_superadmin=True
    )


# ================= SOFT DELETE USER =================

@router.delete("/users/{email}")
def delete_user(
    email: EmailStr,
    db: Session = Depends(get_db),
    superadmin: User = Depends(require_superadmin)
):

    user = db.scalar(
        select(User).where(
            User.email == str(email).lower()
        ).with_for_update()
    )

    if user is None or user.is_deleted:

        raise HTTPException(
            status_code=404,
            detail="Active user not found"
        )

    if user.role == Role.SUPER_ADMIN:

        raise HTTPException(
            status_code=403,
            detail="Super Admin cannot be deleted"
        )

    user.is_deleted = True

    user.deleted_at = datetime.now(timezone.utc)

    user.deleted_by = superadmin.email

    db.commit()

    return {
        "message": "User soft deleted successfully",
        "email": user.email,
        "is_deleted": user.is_deleted,
        "deleted_at": user.deleted_at,
        "deleted_by": user.deleted_by
    }