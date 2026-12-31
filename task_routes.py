from datetime import datetime, timezone
from collections import defaultdict

from fastapi import (
    APIRouter,
    Depends,
    HTTPException,
    Query,
    Path
)

from pydantic import EmailStr

from sqlalchemy import select, func, or_, exists
from sqlalchemy.orm import Session

from app.database import get_db

from app.models import (
    Task,
    User,
    TaskShare,
    TaskComment
)

from app.enums import Role, TaskStatus

from app.schemas import (
    TaskCreate,
    TaskUpdate,
    TaskOut,
    UserSummary,
    CommentOut
)

from app.dependencies import (
    get_current_user,
    require_task_editor,
    require_task_deleter,
    require_superadmin
)

from app.task_access import (
    find_user,
    get_accessible_tasks,
    get_viewable_task,
    get_owned_task,
    get_editable_task
)


router = APIRouter(
    prefix="/tasks",
    tags=["Task Management"]
)


# ================= USER RESPONSE HELPER =================

def build_user_summary(
    user: User | None,
    email: str | None,
    user_id: int | None
):

    if user is not None:

        return UserSummary(
            user_id=user.id,

            name=(
                f"{user.first_name} "
                f"{user.last_name}"
            ),

            username=user.email,

            email=user.email
        )

    if email is not None:

        return UserSummary(
            user_id=user_id,
            name=None,
            username=email,
            email=email
        )

    return None


# ================= BUILD COMPLETE TASK RESPONSE =================

def build_task_responses(
    tasks,
    db: Session,
    current_user: User
):

    tasks = list(tasks)

    if not tasks:

        return []

    task_ids = [task.id for task in tasks]

    # Get sharing details for current user.

    shares = db.scalars(
        select(TaskShare).where(

            TaskShare.task_id.in_(task_ids),

            TaskShare.shared_with_user_id
            == current_user.id,

            TaskShare.is_deleted.is_(False)
        )
    ).all()

    share_map = {
        share.task_id: share
        for share in shares
    }

    # Collect all required employee IDs.

    user_ids = {
        task.assigned_to_user_id
        for task in tasks
        if task.assigned_to_user_id is not None
    }

    user_ids.update(
        share.shared_by_user_id
        for share in shares
    )

    users = []

    if user_ids:

        users = db.scalars(
            select(User).where(
                User.id.in_(user_ids)
            )
        ).all()

    user_map = {
        user.id: user
        for user in users
    }

    # Get all active comments for these tasks.

    comments = db.scalars(
        select(TaskComment).where(

            TaskComment.task_id.in_(task_ids),

            TaskComment.is_deleted.is_(False)

        ).order_by(
            TaskComment.commented_at,
            TaskComment.id
        )
    ).all()

    comment_map = defaultdict(list)

    for comment in comments:

        comment_map[comment.task_id].append(
            CommentOut.model_validate(comment)
        )

    results = []

    for task in tasks:

        share = share_map.get(task.id)

        shared_by = None

        # Determine the user's task-specific access.

        if current_user.role == Role.SUPER_ADMIN:

            access = "super_admin"

        elif (
            task.assigned_to_user_id
            == current_user.id
        ):

            access = "owner"

        elif share is not None:

            access = share.access.value

            shared_by = build_user_summary(

                user_map.get(
                    share.shared_by_user_id
                ),

                share.shared_by,

                share.shared_by_user_id
            )

        else:

            access = "none"

        # Build complete assignee information.

        assigned_to = build_user_summary(

            user_map.get(
                task.assigned_to_user_id
            ),

            task.assigned_to,

            task.assigned_to_user_id
        )

        # Construct final response.

        result = TaskOut(

            id=task.id,

            task_field=task.task_field,

            task_name=task.task_name,

            task_description=task.task_description,

            task_status=task.task_status,

            assigned_by=task.assigned_by,

            assigned_by_user_id=(
                task.assigned_by_user_id
            ),

            assigned_to=assigned_to,

            assigned_to_user_id=(
                task.assigned_to_user_id
            ),

            assigned_to_email=task.assigned_to,

            access=access,

            shared_by=shared_by,

            comments=(
                comment_map[task.id]
                if access != "none"
                else []
            ),

            is_deleted=task.is_deleted,

            deleted_at=task.deleted_at,

            deleted_by=task.deleted_by,

            created_at=task.created_at,

            updated_at=task.updated_at
        )

        results.append(result)

    return results


# ================= CREATE TASK =================

@router.post(
    "",
    response_model=TaskOut,
    status_code=201
)
def create_task(
    data: TaskCreate,
    db: Session = Depends(get_db),
    current_user: User = Depends(
        require_task_editor
    )
):

    # Default assignment is the logged-in user.

    assigned_user = current_user

    if data.assigned_to is not None:

        requested_email = str(
            data.assigned_to
        ).lower()

        # Only Admin or Super Admin can assign
        # tasks to another employee.

        if requested_email != current_user.email:

            if current_user.role not in (
                Role.ADMIN,
                Role.SUPER_ADMIN
            ):

                raise HTTPException(
                    status_code=403,
                    detail=(
                        "Only Admin or Super Admin "
                        "can assign tasks to other users"
                    )
                )

            assigned_user = find_user(
                db,
                requested_email
            )

            if assigned_user is None:

                raise HTTPException(
                    status_code=404,
                    detail="Active assignee not found"
                )

    task = Task(

        task_field=data.task_field,

        task_name=data.task_name,

        task_description=data.task_description,

        task_status=int(data.task_status),

        assigned_by=current_user.email,

        assigned_by_user_id=current_user.id,

        assigned_to=assigned_user.email,

        assigned_to_user_id=assigned_user.id
    )

    db.add(task)

    db.commit()

    db.refresh(task)

    return build_task_responses(
        [task],
        db,
        current_user
    )[0]


# ================= GET ALL TASKS =================

@router.get(
    "",
    response_model=list[TaskOut]
)
def get_all_tasks(

    task_field: str | None = Query(
        None,
        min_length=1,
        max_length=100
    ),

    username: EmailStr | None = None,

    assigned_by: EmailStr | None = None,

    assigned_to: EmailStr | None = None,

    task_status: TaskStatus | None = Query(
        None,
        description=(
            "1 = To Do, "
            "2 = Working on it, "
            "3 = Completed"
        )
    ),

    offset: int = Query(
        0,
        ge=0
    ),

    limit: int = Query(
        20,
        ge=1,
        le=100
    ),

    db: Session = Depends(get_db),

    current_user: User = Depends(
        get_current_user
    )
):

    query = get_accessible_tasks(
        current_user
    )

    # Filter by task field.

    if task_field is not None:

        field = task_field.strip()

        if not field:

            raise HTTPException(
                status_code=422,
                detail="Task field cannot be empty"
            )

        query = query.where(
            func.lower(Task.task_field)
            == field.lower()
        )

    # Filter by username.

    if username is not None:

        email = str(username).lower()

        share_match = exists().where(
            TaskShare.task_id == Task.id,

            TaskShare.shared_with == email,

            TaskShare.is_deleted.is_(False)
        )

        if current_user.role != Role.SUPER_ADMIN:

            share_match = share_match.where(
                or_(
                    Task.assigned_to_user_id
                    == current_user.id,

                    TaskShare.shared_by_user_id
                    == current_user.id,

                    TaskShare.shared_with_user_id
                    == current_user.id
                )
            )

        query = query.where(
            or_(
                Task.assigned_by == email,

                Task.assigned_to == email,

                share_match
            )
        )

    # Filter by task creator.

    if assigned_by is not None:

        query = query.where(
            Task.assigned_by
            == str(assigned_by).lower()
        )

    # Filter by task assignee.

    if assigned_to is not None:

        query = query.where(
            Task.assigned_to
            == str(assigned_to).lower()
        )

    # Filter by progress.

    if task_status is not None:

        query = query.where(
            Task.task_status == int(task_status)
        )

    query = (
        query
        .order_by(Task.id.desc())
        .offset(offset)
        .limit(limit)
    )

    tasks = db.scalars(query).all()

    return build_task_responses(
        tasks,
        db,
        current_user
    )


# ================= GET DELETED TASKS =================

@router.get(
    "/deleted",
    response_model=list[TaskOut]
)
def get_deleted_tasks(
    db: Session = Depends(get_db),

    superadmin: User = Depends(
        require_superadmin
    )
):

    tasks = db.scalars(
        select(Task).where(
            Task.is_deleted.is_(True)
        ).order_by(
            Task.id.desc()
        )
    ).all()

    return build_task_responses(
        tasks,
        db,
        superadmin
    )


# ================= GET SINGLE TASK =================

@router.get(
    "/{task_id}",
    response_model=TaskOut
)
def get_task(

    task_id: int = Path(gt=0),

    db: Session = Depends(get_db),

    current_user: User = Depends(
        get_current_user
    )
):

    task = get_viewable_task(
        task_id,
        db,
        current_user
    )

    return build_task_responses(
        [task],
        db,
        current_user
    )[0]


# ================= EDIT TASK =================

@router.patch(
    "/{task_id}",
    response_model=TaskOut
)
def edit_task(

    data: TaskUpdate,

    task_id: int = Path(gt=0),

    db: Session = Depends(get_db),

    current_user: User = Depends(
        get_current_user
    )
):

    task, can_reassign = get_editable_task(
        task_id,
        db,
        current_user
    )

    update_data = data.model_dump(
        exclude_unset=True
    )

    # Only authorized Admin or Super Admin
    # can reassign tasks.

    if "assigned_to" in update_data:

        if not can_reassign:

            raise HTTPException(
                status_code=403,
                detail=(
                    "Task reassignment requires "
                    "authorized Admin or Super Admin access"
                )
            )

        assigned_user = find_user(
            db,
            update_data.pop("assigned_to")
        )

        if assigned_user is None:

            raise HTTPException(
                status_code=404,
                detail="Active assignee not found"
            )

        # Revoke old shares when ownership changes.

        if (
            task.assigned_to_user_id
            != assigned_user.id
        ):

            shares = db.scalars(
                select(TaskShare).where(

                    TaskShare.task_id == task.id,

                    TaskShare.is_deleted.is_(False)
                )
            ).all()

            now = datetime.now(timezone.utc)

            for share in shares:

                share.is_deleted = True

                share.deleted_at = now

                share.deleted_by = current_user.email

        task.assigned_to = assigned_user.email

        task.assigned_to_user_id = assigned_user.id

    # Update numeric status.

    if "task_status" in update_data:

        update_data["task_status"] = int(
            update_data["task_status"]
        )

    # Update remaining fields.

    for field, value in update_data.items():

        setattr(task, field, value)

    db.commit()

    db.refresh(task)

    return build_task_responses(
        [task],
        db,
        current_user
    )[0]


# ================= SOFT DELETE TASK =================

@router.delete("/{task_id}")
def delete_task(

    task_id: int = Path(gt=0),

    db: Session = Depends(get_db),

    current_user: User = Depends(
        require_task_deleter
    )
):

    task = get_owned_task(
        task_id,
        db,
        current_user
    )

    now = datetime.now(timezone.utc)

    task.is_deleted = True

    task.deleted_at = now

    task.deleted_by = current_user.email

    # Revoke task sharing permissions.

    shares = db.scalars(
        select(TaskShare).where(

            TaskShare.task_id == task.id,

            TaskShare.is_deleted.is_(False)
        )
    ).all()

    for share in shares:

        share.is_deleted = True

        share.deleted_at = now

        share.deleted_by = current_user.email

    db.commit()

    return {

        "message": "Task soft deleted successfully",

        "task_id": task.id,

        "is_deleted": task.is_deleted,

        "deleted_at": task.deleted_at,

        "deleted_by": task.deleted_by
    }