from datetime import date, datetime

from sqlalchemy import (
    String,
    Integer,
    Boolean,
    Date,
    DateTime,
    Text,
    ForeignKey,
    CheckConstraint,
    UniqueConstraint,
    Enum as SAEnum,
    func,
    false
)

from sqlalchemy.orm import Mapped, mapped_column

from app.database import Base

from app.enums import (
    Role,
    Gender,
    TaskStatus,
    ShareAccess
)


# ================= ENUM CONFIGURATION =================

def enum_type(enum_class, name):

    return SAEnum(
        enum_class,
        name=name,
        native_enum=False,
        create_constraint=True,
        validate_strings=True,
        values_callable=lambda cls: [
            item.value for item in cls
        ]
    )


# ================= SOFT DELETE MIXIN =================

class SoftDeleteMixin:

    is_deleted: Mapped[bool] = mapped_column(
        Boolean,
        default=False,
        server_default=false(),
        nullable=False
    )

    deleted_at: Mapped[datetime | None] = mapped_column(
        DateTime(timezone=True),
        nullable=True
    )

    deleted_by: Mapped[str | None] = mapped_column(
        String(320),
        nullable=True
    )


# ================= USER MODEL =================

class User(SoftDeleteMixin, Base):

    __tablename__ = "users"

    id: Mapped[int] = mapped_column(
        Integer,
        primary_key=True
    )

    first_name: Mapped[str] = mapped_column(
        String(100),
        nullable=False
    )

    last_name: Mapped[str] = mapped_column(
        String(100),
        nullable=False
    )

    email: Mapped[str] = mapped_column(
        String(320),
        unique=True,
        index=True,
        nullable=False
    )

    password_hash: Mapped[str] = mapped_column(
        String(255),
        nullable=False
    )

    dob: Mapped[date | None] = mapped_column(
        Date,
        nullable=True
    )

    gender: Mapped[Gender | None] = mapped_column(
        enum_type(Gender, "user_gender"),
        nullable=True
    )

    phone_number: Mapped[str | None] = mapped_column(
        String(16),
        nullable=True
    )

    role: Mapped[Role] = mapped_column(
        enum_type(Role, "user_role"),
        default=Role.VIEWER,
        nullable=False
    )

    requested_role: Mapped[Role | None] = mapped_column(
        enum_type(Role, "requested_user_role"),
        nullable=True
    )

    created_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True),
        server_default=func.now()
    )

    updated_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True),
        server_default=func.now(),
        onupdate=func.now()
    )


# ================= TASK MODEL =================

class Task(SoftDeleteMixin, Base):

    __tablename__ = "tasks"

    __table_args__ = (
        CheckConstraint(
            "task_status IN (1, 2, 3)",
            name="task_status_enum"
        ),
    )

    id: Mapped[int] = mapped_column(
        Integer,
        primary_key=True
    )

    task_field: Mapped[str] = mapped_column(
        String(100),
        nullable=False
    )

    task_name: Mapped[str] = mapped_column(
        String(200),
        nullable=False
    )

    task_description: Mapped[str] = mapped_column(
        Text,
        nullable=False
    )

    task_status: Mapped[int] = mapped_column(
        Integer,
        default=TaskStatus.TODO.value,
        nullable=False
    )

    assigned_by_user_id: Mapped[int | None] = mapped_column(
        ForeignKey("users.id", ondelete="SET NULL"),
        nullable=True
    )

    assigned_by: Mapped[str] = mapped_column(
        String(320),
        nullable=False
    )

    assigned_to_user_id: Mapped[int | None] = mapped_column(
        ForeignKey("users.id", ondelete="SET NULL"),
        nullable=True
    )

    assigned_to: Mapped[str | None] = mapped_column(
        String(320),
        nullable=True
    )

    created_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True),
        server_default=func.now()
    )

    updated_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True),
        server_default=func.now(),
        onupdate=func.now()
    )


# ================= TASK SHARE MODEL =================

class TaskShare(SoftDeleteMixin, Base):

    __tablename__ = "task_shares"

    __table_args__ = (
        UniqueConstraint(
            "task_id",
            "shared_with_user_id",
            name="uq_task_shared_user"
        ),
    )

    id: Mapped[int] = mapped_column(
        Integer,
        primary_key=True
    )

    task_id: Mapped[int] = mapped_column(
        ForeignKey("tasks.id"),
        nullable=False,
        index=True
    )

    shared_by_user_id: Mapped[int] = mapped_column(
        ForeignKey("users.id"),
        nullable=False
    )

    shared_with_user_id: Mapped[int] = mapped_column(
        ForeignKey("users.id"),
        nullable=False,
        index=True
    )

    shared_by: Mapped[str] = mapped_column(
        String(320),
        nullable=False
    )

    shared_with: Mapped[str] = mapped_column(
        String(320),
        nullable=False
    )

    access: Mapped[ShareAccess] = mapped_column(
        enum_type(
            ShareAccess,
            "task_share_access"
        ),
        default=ShareAccess.VIEWER,
        server_default="viewer",
        nullable=False
    )

    created_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True),
        server_default=func.now()
    )


# ================= TASK COMMENT MODEL =================

class TaskComment(SoftDeleteMixin, Base):

    __tablename__ = "task_comments"

    id: Mapped[int] = mapped_column(
        Integer,
        primary_key=True
    )

    task_id: Mapped[int] = mapped_column(
        ForeignKey("tasks.id"),
        nullable=False,
        index=True
    )

    comment: Mapped[str] = mapped_column(
        Text,
        nullable=False
    )

    commented_by_user_id: Mapped[int] = mapped_column(
        ForeignKey("users.id"),
        nullable=False,
        index=True
    )

    commented_by: Mapped[str] = mapped_column(
        String(320),
        nullable=False
    )

    commented_by_name: Mapped[str] = mapped_column(
        String(201),
        nullable=False
    )

    commented_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True),
        server_default=func.now()
    )

    updated_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True),
        server_default=func.now(),
        onupdate=func.now()
    )