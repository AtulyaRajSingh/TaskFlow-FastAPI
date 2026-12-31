from fastapi import HTTPException

from sqlalchemy import select, exists, or_
from sqlalchemy.orm import Session

from app.models import (
    User,
    Task,
    TaskShare
)

from app.enums import Role, ShareAccess


# ================= FIND ACTIVE USER =================

def find_user(db: Session, email: str):

    return db.scalar(
        select(User).where(
            User.email == str(email).strip().lower(),
            User.is_deleted.is_(False)
        )
    )


# ================= ACCESSIBLE TASK QUERY =================

def get_accessible_tasks(current_user: User):

    query = select(Task).where(
        Task.is_deleted.is_(False)
    )

    if current_user.role == Role.SUPER_ADMIN:

        return query

    shared_task = exists().where(
        TaskShare.task_id == Task.id,

        TaskShare.shared_with_user_id
        == current_user.id,

        TaskShare.is_deleted.is_(False)
    )

    return query.where(
        or_(
            Task.assigned_to_user_id
            == current_user.id,

            shared_task
        )
    )


# ================= TASK VIEW ACCESS =================

def get_viewable_task(
    task_id: int,
    db: Session,
    current_user: User,
    lock: bool = False
):

    query = get_accessible_tasks(
        current_user
    ).where(
        Task.id == task_id
    )

    if lock:

        query = query.with_for_update()

    task = db.scalar(query)

    if task is None:

        raise HTTPException(
            status_code=404,
            detail="Task not found or not accessible"
        )

    # Recheck permissions after acquiring a lock.

    if lock:

        task = db.scalar(
            get_accessible_tasks(current_user)
            .where(Task.id == task_id)
            .execution_options(
                populate_existing=True
            )
        )

        if task is None:

            raise HTTPException(
                status_code=404,
                detail="Task access is no longer available"
            )

    return task


# ================= TASK OWNER ACCESS =================

def get_owned_task(
    task_id: int,
    db: Session,
    current_user: User
):

    query = select(Task).where(
        Task.id == task_id,
        Task.is_deleted.is_(False)
    )

    if current_user.role != Role.SUPER_ADMIN:

        query = query.where(
            Task.assigned_to_user_id
            == current_user.id
        )

    task = db.scalar(
        query.with_for_update()
    )

    if task is None:

        raise HTTPException(
            status_code=404,
            detail=(
                "Task not found or "
                "modification not allowed"
            )
        )

    return task


# ================= TASK EDIT ACCESS =================

def get_editable_task(
    task_id: int,
    db: Session,
    current_user: User
):

    task = get_viewable_task(
        task_id,
        db,
        current_user,
        lock=True
    )

    # Super Admin: edit and reassign any task.

    if current_user.role == Role.SUPER_ADMIN:

        return task, True

    # Admin: edit and reassign owned tasks.

    if task.assigned_to_user_id == current_user.id:

        if current_user.role == Role.ADMIN:

            return task, True

        # Developer: edit own task, not reassignment.

        if current_user.role == Role.DEVELOPER:

            return task, False

        raise HTTPException(
            status_code=403,
            detail="Your role cannot edit this task"
        )

    # Check shared Editor access.

    share = db.scalar(
        select(TaskShare).where(
            TaskShare.task_id == task.id,

            TaskShare.shared_with_user_id
            == current_user.id,

            TaskShare.is_deleted.is_(False),

            TaskShare.access == ShareAccess.EDITOR
        )
    )

    if share is not None:

        return task, False

    raise HTTPException(
        status_code=403,
        detail="You only have Viewer access to this task"
    )