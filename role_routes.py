from fastapi import (
    APIRouter,
    Depends,
    HTTPException
)

from pydantic import EmailStr

from sqlalchemy import select
from sqlalchemy.orm import Session

from app.database import get_db

from app.models import User

from app.enums import Role

from app.schemas import (
    RoleUpdate,
    UserOut
)

from app.dependencies import (
    get_current_user,
    require_superadmin
)


router = APIRouter(
    prefix="/roles",
    tags=["Roles"]
)


# ================= GET ROLE PERMISSIONS =================

@router.get("")
def get_roles(
    current_user: User = Depends(
        get_current_user
    )
):

    return {

        "viewer": [

            "view_assigned_tasks",
            "view_shared_tasks",
            "share_assigned_tasks",
            "comment_on_accessible_tasks",
            "edit_own_comments",
            "delete_own_comments"
        ],

        "developer": [

            "view_assigned_tasks",
            "view_shared_tasks",
            "create_tasks_for_self",
            "edit_assigned_tasks",
            "share_assigned_tasks",
            "comment_on_accessible_tasks",
            "edit_own_comments",
            "delete_own_comments"
        ],

        "admin": [

            "view_assigned_tasks",
            "view_shared_tasks",
            "create_tasks_for_self",
            "assign_tasks_to_other_users",
            "edit_assigned_tasks",
            "reassign_owned_tasks",
            "delete_assigned_tasks",
            "share_assigned_tasks",
            "comment_on_accessible_tasks",
            "edit_own_comments",
            "delete_own_comments"
        ],

        "super_admin": [

            "manage_all_tasks",
            "manage_all_users",
            "assign_tasks_to_other_users",
            "reassign_all_tasks",
            "assign_roles",
            "manage_task_sharing",
            "view_deleted_records",
            "comment_on_all_active_tasks",
            "edit_own_comments",
            "delete_all_comments"
        ],

        "task_specific_access": {

            "viewer": [
                "view_shared_task",
                "comment_on_shared_task"
            ],

            "editor": [
                "view_shared_task",
                "edit_shared_task_content",
                "update_shared_task_status",
                "comment_on_shared_task"
            ]
        }
    }


# ================= ASSIGN USER ROLE =================

@router.patch(
    "/users/{email}",
    response_model=UserOut
)
def assign_role(

    email: EmailStr,

    data: RoleUpdate,

    db: Session = Depends(get_db),

    superadmin: User = Depends(
        require_superadmin
    )
):

    user = db.scalar(
        select(User).where(

            User.email == str(email).lower(),

            User.is_deleted.is_(False)

        ).with_for_update()
    )

    if user is None:

        raise HTTPException(
            status_code=404,
            detail="Active user not found"
        )

    if user.role == Role.SUPER_ADMIN:

        raise HTTPException(
            status_code=403,
            detail="Super Admin role cannot be modified"
        )

    user.role = Role(
        data.role.value
    )

    user.requested_role = None

    db.commit()

    db.refresh(user)

    return user