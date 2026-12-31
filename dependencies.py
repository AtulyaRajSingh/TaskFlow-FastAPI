import jwt

from fastapi import Depends, HTTPException, status
from fastapi.security import OAuth2PasswordBearer

from sqlalchemy.orm import Session

from app.database import get_db
from app.models import User
from app.enums import Role
from app.config import SECRET_KEY, ALGORITHM


oauth2_scheme = OAuth2PasswordBearer(
    tokenUrl="/auth/login"
)


def get_current_user(
    token: str = Depends(oauth2_scheme),
    db: Session = Depends(get_db)
):

    credentials_exception = HTTPException(
        status_code=status.HTTP_401_UNAUTHORIZED,
        detail="Invalid or expired access token",
        headers={"WWW-Authenticate": "Bearer"}
    )

    try:

        payload = jwt.decode(
            token,
            SECRET_KEY,
            algorithms=[ALGORITHM],
            options={"require": ["sub", "exp"]}
        )

        user_id = int(payload["sub"])

    except (
        jwt.InvalidTokenError,
        ValueError,
        TypeError,
        KeyError
    ):

        raise credentials_exception

    user = db.get(User, user_id)

    if user is None:
        raise credentials_exception

    if user.is_deleted:

        raise HTTPException(
            status_code=403,
            detail="This user account has been deleted"
        )

    return user


def require_roles(*allowed_roles: Role):

    def role_checker(
        current_user: User = Depends(get_current_user)
    ):

        if current_user.role not in allowed_roles:

            raise HTTPException(
                status_code=403,
                detail="You do not have permission"
            )

        return current_user

    return role_checker


require_superadmin = require_roles(
    Role.SUPER_ADMIN
)

require_task_editor = require_roles(
    Role.SUPER_ADMIN,
    Role.ADMIN,
    Role.DEVELOPER
)

require_task_deleter = require_roles(
    Role.SUPER_ADMIN,
    Role.ADMIN
)