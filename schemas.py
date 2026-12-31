from datetime import date, datetime
from typing import Annotated, Literal

from pydantic import (
    BaseModel,
    EmailStr,
    SecretStr,
    ConfigDict,
    StringConstraints,
    field_validator,
    model_validator,
    computed_field,
    Field
)

from app.enums import (
    Role,
    PublicRole,
    Gender,
    TaskStatus,
    ShareAccess
)


# ================= COMMON VALIDATIONS =================

Name = Annotated[
    str,
    StringConstraints(
        strip_whitespace=True,
        min_length=1,
        max_length=100
    )
]

Phone = Annotated[
    str,
    StringConstraints(
        pattern=r"^\+?[0-9]{10,15}$"
    )
]

TaskName = Annotated[
    str,
    StringConstraints(
        strip_whitespace=True,
        min_length=3,
        max_length=200
    )
]

Description = Annotated[
    str,
    StringConstraints(
        strip_whitespace=True,
        min_length=5,
        max_length=5000
    )
]

CommentText = Annotated[
    str,
    StringConstraints(
        strip_whitespace=True,
        min_length=1,
        max_length=5000
    )
]


# ================= USER REGISTRATION =================

class UserRegister(BaseModel):

    model_config = ConfigDict(extra="forbid")

    first_name: Name
    last_name: Name
    email: EmailStr
    password: SecretStr
    confirm_password: SecretStr
    dob: date
    gender: Gender
    phone_number: Phone
    role: PublicRole

    @field_validator("email")
    @classmethod
    def normalize_email(cls, value):

        return str(value).lower()

    @field_validator("dob")
    @classmethod
    def validate_dob(cls, value):

        if value >= date.today():

            raise ValueError(
                "Date of birth must be in the past"
            )

        return value

    @field_validator("password")
    @classmethod
    def validate_password(cls, value):

        password = value.get_secret_value()

        if not 8 <= len(password) <= 128:
            raise ValueError(
                "Password must contain 8 to 128 characters"
            )

        if not any(c.isupper() for c in password):
            raise ValueError("Uppercase letter required")

        if not any(c.islower() for c in password):
            raise ValueError("Lowercase letter required")

        if not any(c.isdigit() for c in password):
            raise ValueError("Number required")

        if not any(
            not c.isalnum() and not c.isspace()
            for c in password
        ):
            raise ValueError("Special character required")

        return value

    @model_validator(mode="after")
    def check_passwords(self):

        if (
            self.password.get_secret_value()
            != self.confirm_password.get_secret_value()
        ):

            raise ValueError("Passwords do not match")

        return self


# ================= USER RESPONSE =================

class UserOut(BaseModel):

    model_config = ConfigDict(from_attributes=True)

    id: int
    first_name: str
    last_name: str
    email: EmailStr

    dob: date | None
    gender: Gender | None
    phone_number: str | None

    role: Role
    requested_role: Role | None

    is_deleted: bool
    deleted_at: datetime | None
    deleted_by: str | None

    created_at: datetime
    updated_at: datetime


# ================= USER SUMMARY =================

class UserSummary(BaseModel):

    user_id: int | None
    name: str | None
    username: EmailStr
    email: EmailStr


# ================= JWT TOKEN =================

class Token(BaseModel):

    access_token: str
    token_type: str = "bearer"


# ================= ROLE UPDATE =================

class RoleUpdate(BaseModel):

    model_config = ConfigDict(extra="forbid")

    role: PublicRole


# ================= TASK CREATE =================

class TaskCreate(BaseModel):

    model_config = ConfigDict(extra="forbid")

    task_field: Name
    task_name: TaskName
    task_description: Description

    task_status: TaskStatus = TaskStatus.TODO

    assigned_to: EmailStr | None = Field(
        default=None,
        description=(
            "Optional. Only Admin or Super Admin "
            "can assign tasks to other employees. "
            "Omit to assign the task to yourself."
        )
    )

    @field_validator("task_status", mode="before")
    @classmethod
    def validate_status(cls, value):

        if isinstance(value, bool):

            raise ValueError(
                "Use status 1, 2 or 3"
            )

        return value


# ================= TASK UPDATE =================

class TaskUpdate(BaseModel):

    model_config = ConfigDict(extra="forbid")

    task_field: Name | None = None
    task_name: TaskName | None = None
    task_description: Description | None = None
    task_status: TaskStatus | None = None
    assigned_to: EmailStr | None = None

    @field_validator("task_status", mode="before")
    @classmethod
    def validate_status(cls, value):

        if isinstance(value, bool):

            raise ValueError(
                "Use status 1, 2 or 3"
            )

        return value

    @model_validator(mode="after")
    def validate_update(self):

        if not self.model_fields_set:

            raise ValueError(
                "Provide at least one field"
            )

        for field in self.model_fields_set:

            if getattr(self, field) is None:

                raise ValueError(
                    f"{field} cannot be null"
                )

        return self


# ================= COMMENT CREATE =================

class CommentCreate(BaseModel):

    model_config = ConfigDict(extra="forbid")

    task_id: int = Field(gt=0)

    comment: CommentText


# ================= COMMENT UPDATE =================

class CommentUpdate(BaseModel):

    model_config = ConfigDict(extra="forbid")

    comment: CommentText


# ================= COMMENT RESPONSE =================

class CommentOut(BaseModel):

    model_config = ConfigDict(from_attributes=True)

    id: int

    task_id: int

    comment: str

    commented_by_user_id: int

    commented_by: EmailStr

    commented_by_name: str

    commented_at: datetime

    updated_at: datetime

    is_deleted: bool

    deleted_at: datetime | None

    deleted_by: str | None

    @computed_field
    @property
    def commented_by_username(self) -> str:

        return str(self.commented_by)


# ================= TASK RESPONSE =================

class TaskOut(BaseModel):

    model_config = ConfigDict(from_attributes=True)

    id: int

    task_field: str

    task_name: str

    task_description: str

    task_status: TaskStatus

    assigned_by: EmailStr

    assigned_by_user_id: int | None

    assigned_to: UserSummary | None

    assigned_to_user_id: int | None

    assigned_to_email: EmailStr | None

    access: Literal[
        "owner",
        "editor",
        "viewer",
        "super_admin",
        "none"
    ]

    shared_by: UserSummary | None = None

    comments: list[CommentOut] = Field(
        default_factory=list
    )

    is_deleted: bool

    deleted_at: datetime | None

    deleted_by: str | None

    created_at: datetime

    updated_at: datetime

    @computed_field
    @property
    def task_status_name(self) -> str:

        return self.task_status.label


# ================= TASK SHARE CREATE =================

class TaskShareCreate(BaseModel):

    model_config = ConfigDict(extra="forbid")

    task_id: int = Field(gt=0)

    shared_with: EmailStr

    access: ShareAccess


# ================= TASK SHARE UPDATE =================

class TaskShareUpdate(BaseModel):

    model_config = ConfigDict(extra="forbid")

    access: ShareAccess


# ================= TASK SHARE RESPONSE =================

class TaskShareOut(BaseModel):

    model_config = ConfigDict(from_attributes=True)

    id: int
    task_id: int

    shared_by_user_id: int
    shared_with_user_id: int

    shared_by: EmailStr
    shared_with: EmailStr

    access: ShareAccess

    is_deleted: bool
    deleted_at: datetime | None
    deleted_by: str | None

    created_at: datetime