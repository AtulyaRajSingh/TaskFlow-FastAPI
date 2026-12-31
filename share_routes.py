from datetime import datetime, timezone

from fastapi import (
    APIRouter,
    Depends,
    HTTPException,
    Path
)

from sqlalchemy import select, or_
from sqlalchemy.orm import Session
from sqlalchemy.exc import IntegrityError

from app.database import get_db

from app.models import (
    Task,
    User,
    TaskShare
)

from app.enums import Role

from app.schemas import (
    TaskShareCreate,
    TaskShareUpdate,
    TaskShareOut
)

from app.dependencies import get_current_user


router = APIRouter(
    prefix="/shares",
    tags=["Task Sharing"]
)


# ================= SHARE MANAGEMENT PERMISSION =================

def get_manageable_share(
    share_id: int,
    db: Session,
    current_user: User
):

    initial_share = db.get(TaskShare, share_id)

    if initial_share is None:

        raise HTTPException(
            status_code=404,
            detail="Share not found"
        )

    task = db.scalar(
        select(Task).where(
            Task.id == initial_share.task_id,
            Task.is_deleted.is_(False)
        ).with_for_update()
    )

    if task is None:

        raise HTTPException(
            status_code=404,
            detail="Active task not found"
        )

    if (
        current_user.role != Role.SUPER_ADMIN
        and task.assigned_to_user_id != current_user.id
    ):

        raise HTTPException(
            status_code=404,
            detail="Share not found or management not allowed"
        )

    share = db.scalar(
        select(TaskShare).where(
            TaskShare.id == share_id,
            TaskShare.is_deleted.is_(False)
        ).with_for_update().execution_options(
            populate_existing=True
        )
    )

    if share is None:

        raise HTTPException(
            status_code=404,
            detail="Active share not found"
        )

    return share


# ================= SHARE TASK =================

@router.post(
    "",
    response_model=TaskShareOut,
    status_code=201
)
def share_task(
    data: TaskShareCreate,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user)
):

    task = db.scalar(
        select(Task).where(
            Task.id == data.task_id,
            Task.is_deleted.is_(False)
        ).with_for_update()
    )

    if task is None:

        raise HTTPException(
            status_code=404,
            detail="Task not found"
        )

    # Only original assignee or Super Admin can share.

    if (
        current_user.role != Role.SUPER_ADMIN
        and task.assigned_to_user_id != current_user.id
    ):

        raise HTTPException(
            status_code=404,
            detail="Task not found or sharing not allowed"
        )

    # Find recipient.

    recipient = db.scalar(
        select(User).where(
            User.email == str(data.shared_with).lower(),
            User.is_deleted.is_(False)
        )
    )

    if recipient is None:

        raise HTTPException(
            status_code=404,
            detail="Active recipient not found"
        )

    if recipient.id == current_user.id:

        raise HTTPException(
            status_code=400,
            detail="You cannot share a task with yourself"
        )

    if recipient.id == task.assigned_to_user_id:

        raise HTTPException(
            status_code=400,
            detail="User is already assigned to this task"
        )

    # Check existing share.

    existing_share = db.scalar(
        select(TaskShare).where(
            TaskShare.task_id == task.id,
            TaskShare.shared_with_user_id == recipient.id
        )
    )

    if existing_share:

        if not existing_share.is_deleted:

            raise HTTPException(
                status_code=409,
                detail=(
                    "Task is already shared. "
                    "Use PATCH to change access."
                )
            )

        # Reactivate revoked share.

        existing_share.is_deleted = False

        existing_share.deleted_at = None

        existing_share.deleted_by = None

        existing_share.shared_by = current_user.email

        existing_share.shared_by_user_id = current_user.id

        existing_share.access = data.access

        existing_share.created_at = datetime.now(
            timezone.utc
        )

        db.commit()
        db.refresh(existing_share)

        return existing_share

    # Create share with selected permission.

    share = TaskShare(

        task_id=task.id,

        shared_by_user_id=current_user.id,

        shared_with_user_id=recipient.id,

        shared_by=current_user.email,

        shared_with=recipient.email,

        access=data.access
    )

    db.add(share)

    try:

        db.commit()

    except IntegrityError:

        db.rollback()

        raise HTTPException(
            status_code=409,
            detail="Task sharing conflict"
        )

    db.refresh(share)

    return share


# ================= GET SHARES =================

@router.get(
    "",
    response_model=list[TaskShareOut]
)
def get_shares(
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user)
):

    query = (
        select(TaskShare)
        .join(Task, Task.id == TaskShare.task_id)
        .join(
            User,
            User.id == TaskShare.shared_with_user_id
        )
        .where(
            TaskShare.is_deleted.is_(False),
            Task.is_deleted.is_(False),
            User.is_deleted.is_(False)
        )
    )

    if current_user.role != Role.SUPER_ADMIN:

        query = query.where(
            or_(
                TaskShare.shared_by_user_id == current_user.id,
                TaskShare.shared_with_user_id == current_user.id,
                Task.assigned_to_user_id == current_user.id
            )
        )

    return db.scalars(
        query.order_by(TaskShare.id.desc())
    ).all()


# ================= GET RECEIVED SHARES =================

@router.get(
    "/received",
    response_model=list[TaskShareOut]
)
def get_received_shares(
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user)
):

    query = (
        select(TaskShare)
        .join(Task, Task.id == TaskShare.task_id)
        .where(
            TaskShare.shared_with_user_id == current_user.id,
            TaskShare.is_deleted.is_(False),
            Task.is_deleted.is_(False)
        )
    )

    return db.scalars(
        query.order_by(TaskShare.id.desc())
    ).all()


# ================= UPDATE SHARING ACCESS =================

@router.patch(
    "/{share_id}",
    response_model=TaskShareOut
)
def update_share_access(
    data: TaskShareUpdate,
    share_id: int = Path(gt=0),
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user)
):

    share = get_manageable_share(
        share_id,
        db,
        current_user
    )

    recipient = db.get(
        User,
        share.shared_with_user_id
    )

    if recipient is None or recipient.is_deleted:

        raise HTTPException(
            status_code=404,
            detail="Active recipient not found"
        )

    share.access = data.access

    db.commit()
    db.refresh(share)

    return share


# ================= REVOKE SHARING =================

@router.delete("/{share_id}")
def revoke_share(
    share_id: int = Path(gt=0),
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user)
):

    share = get_manageable_share(
        share_id,
        db,
        current_user
    )

    share.is_deleted = True

    share.deleted_at = datetime.now(
        timezone.utc
    )

    share.deleted_by = current_user.email

    db.commit()

    return {
        "message": "Task sharing revoked successfully",
        "share_id": share.id,
        "task_id": share.task_id,
        "shared_with": share.shared_with
    }