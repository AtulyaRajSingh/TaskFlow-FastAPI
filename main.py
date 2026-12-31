from fastapi import FastAPI, Request

from fastapi.exceptions import RequestValidationError
from fastapi.responses import JSONResponse

from app.auth import router as auth_router

from app.task_routes import router as task_router

from app.share_routes import router as share_router

from app.comment_routes import router as comment_router

from app.role_routes import router as role_router


tags_metadata = [

    {
        "name": "Authentication",
        "description": (
            "Registration, login and user management"
        )
    },

    {
        "name": "Task Management",
        "description": (
            "Create, assign, view, edit "
            "and soft delete tasks"
        )
    },

    {
        "name": "Task Sharing",
        "description": (
            "Share tasks with Editor or Viewer access"
        )
    },

    {
        "name": "Comment Section",
        "description": (
            "Create, view, edit and delete task comments"
        )
    },

    {
        "name": "Roles",
        "description": (
            "Role-based access control"
        )
    }
]


app = FastAPI(

    title="Task Management System",

    description=(
        "Task Management Backend with JWT, RBAC, "
        "PostgreSQL, Task Sharing and Comments"
    ),

    version="3.0.0",

    openapi_tags=tags_metadata
)


app.include_router(auth_router)

app.include_router(task_router)

app.include_router(share_router)

app.include_router(comment_router)

app.include_router(role_router)


@app.exception_handler(RequestValidationError)
async def validation_exception_handler(
    request: Request,
    exc: RequestValidationError
):

    errors = [

        {
            "loc": error["loc"],

            "msg": error["msg"],

            "type": error["type"]
        }

        for error in exc.errors()
    ]

    return JSONResponse(

        status_code=422,

        content={
            "detail": errors
        }
    )


@app.get("/", include_in_schema=False)
def home():

    return {

        "message": "Task Management System is running",

        "version": "3.0.0",

        "swagger_ui": "/docs"
    }