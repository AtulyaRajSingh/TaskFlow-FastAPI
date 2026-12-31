from datetime import datetime, timezone

from fastapi import (
    APIRouter,
    Depends,
    HTTPException,
    Path
)

from sqlalchemy import select
from sqlalchemy.orm import Session

from app.database import get_db

from app.models import (
    User,
    TaskComment
)

from app.enums import Role

from app.schemas import (
    CommentCreate,
    CommentUpdate,
    CommentOut
)

from app.dependencies import get_current_user

from app.task_access import get_viewable_task


router = APIRouter(
    prefix="/comments",
    tags=["Comment Section"]
)


# ================= COMMENT ACCESS HELPER =================

def get_accessible_comment(
    comment_id: int,
    db: Session,
    current_user: User
):

    # Find existing active comment.

    initial_comment = db.execute(
        select(
            TaskComment.id,
            TaskComment.task_id
        ).where(

            TaskComment.id == comment_id,

            TaskComment.is_deleted.is_(False)
        )
    ).one_or_none()

    if initial_comment is None:

        raise HTTPException(
            status_code=404,
            detail="Comment not found"
        )

    # Check whether current user has task access.

    get_viewable_task(
        initial_comment.task_id,
        db,
        current_user,
        lock=True
    )

    # Lock the comment before modification.

    comment = db.scalar(
        select(TaskComment).where(

            TaskComment.id == comment_id,

            TaskComment.is_deleted.is_(False)

        ).with_for_update()
    )

    if comment is None:

        raise HTTPException(
            status_code=404,
            detail="Active comment not found"
        )

    return comment


# ================= CREATE COMMENT =================

@router.post(
    "",
    response_model=CommentOut,
    status_code=201
)
def create_comment(

    data: CommentCreate,

    db: Session = Depends(get_db),

    current_user: User = Depends(
        get_current_user
    )
):

    # Any user who can view the task
    # is allowed to comment.

    task = get_viewable_task(
        data.task_id,
        db,
        current_user,
        lock=True
    )

    comment = TaskComment(

        task_id=task.id,

        comment=data.comment,

        commented_by_user_id=current_user.id,

        commented_by=current_user.email,

        commented_by_name=(
            f"{current_user.first_name} "
            f"{current_user.last_name}"
        )
    )

    db.add(comment)

    db.commit()

    db.refresh(comment)

    return comment


# ================= GET TASK COMMENTS =================

@router.get(
    "/{task_id}",
    response_model=list[CommentOut]
)
def get_task_comments(

    task_id: int = Path(gt=0),

    db: Session = Depends(get_db),

    current_user: User = Depends(
        get_current_user
    )
):

    # Verify task viewing permission.

    get_viewable_task(
        task_id,
        db,
        current_user
    )

    comments = db.scalars(
        select(TaskComment).where(

            TaskComment.task_id == task_id,

            TaskComment.is_deleted.is_(False)

        ).order_by(

            TaskComment.commented_at,

            TaskComment.id
        )
    ).all()

    return comments


# ================= EDIT COMMENT =================

@router.patch(
    "/{comment_id}",
    response_model=CommentOut
)
def edit_comment(

    data: CommentUpdate,

    comment_id: int = Path(gt=0),

    db: Session = Depends(get_db),

    current_user: User = Depends(
        get_current_user
    )
):

    comment = get_accessible_comment(
        comment_id,
        db,
        current_user
    )

    # Only the original comment author
    # can edit their comment.

    if (
        comment.commented_by_user_id
        != current_user.id
    ):

        raise HTTPException(
            status_code=403,
            detail="You can only edit your own comments"
        )

    comment.comment = data.comment

    comment.updated_at = datetime.now(
        timezone.utc
    )

    db.commit()

    db.refresh(comment)

    return comment


# ================= SOFT DELETE COMMENT =================

@router.delete("/{comment_id}")
def delete_comment(

    comment_id: int = Path(gt=0),

    db: Session = Depends(get_db),

    current_user: User = Depends(
        get_current_user
    )
):

    comment = get_accessible_comment(
        comment_id,
        db,
        current_user
    )

    # Author or Super Admin can delete.

    if (

        current_user.role != Role.SUPER_ADMIN

        and comment.commented_by_user_id
        != current_user.id
    ):

        raise HTTPException(
            status_code=403,
            detail="You can only delete your own comments"
        )

    comment.is_deleted = True

    comment.deleted_at = datetime.now(
        timezone.utc
    )

    comment.deleted_by = current_user.email

    db.commit()

    return {

        "message": "Comment soft deleted successfully",

        "comment_id": comment.id,

        "task_id": comment.task_id,

        "is_deleted": comment.is_deleted,

        "deleted_at": comment.deleted_at,

        "deleted_by": comment.deleted_by
    }