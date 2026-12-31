from enum import Enum, IntEnum


# ================= USER ROLES =================

class Role(str, Enum):

    SUPER_ADMIN = "super_admin"
    ADMIN = "admin"
    DEVELOPER = "developer"
    VIEWER = "viewer"


# ================= PUBLIC ROLES =================

class PublicRole(str, Enum):

    ADMIN = "admin"
    DEVELOPER = "developer"
    VIEWER = "viewer"


# ================= GENDER =================

class Gender(str, Enum):

    MALE = "male"
    FEMALE = "female"
    OTHER = "other"
    PREFER_NOT_TO_SAY = "prefer_not_to_say"


# ================= TASK STATUS =================

class TaskStatus(IntEnum):

    TODO = 1
    WORKING = 2
    COMPLETED = 3

    @property
    def label(self):

        return {
            TaskStatus.TODO: "To Do",
            TaskStatus.WORKING: "Working on it",
            TaskStatus.COMPLETED: "Completed"
        }[self]


# ================= TASK SHARING ACCESS =================

class ShareAccess(str, Enum):

    EDITOR = "editor"
    VIEWER = "viewer"