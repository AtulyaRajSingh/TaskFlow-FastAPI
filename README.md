
<div align="center">

# 🚀 TaskFlow – Task Management Backend

### Secure • Scalable • Collaborative

An enterprise-style task management REST API powered by FastAPI, PostgreSQL, JWT Authentication and Role-Based Access Control.

![Python](https://img.shields.io/badge/Python-3776AB?style=for-the-badge&logo=python&logoColor=white)
![FastAPI](https://img.shields.io/badge/FastAPI-009688?style=for-the-badge&logo=fastapi&logoColor=white)
![PostgreSQL](https://img.shields.io/badge/PostgreSQL-4169E1?style=for-the-badge&logo=postgresql&logoColor=white)
![SQLAlchemy](https://img.shields.io/badge/SQLAlchemy-D71F00?style=for-the-badge&logo=sqlalchemy&logoColor=white)
![Swagger](https://img.shields.io/badge/Swagger-85EA2D?style=for-the-badge&logo=swagger&logoColor=black)
![JWT](https://img.shields.io/badge/JWT-000000?style=for-the-badge&logo=jsonwebtokens&logoColor=white)
![VS Code](https://img.shields.io/badge/VS_Code-007ACC?style=for-the-badge&logo=visualstudiocode&logoColor=white)

---

**Authentication | Authorization | Task Management | Collaboration | Audit Tracking**

</div>

## 📌 Project Overview

TaskFlow is a backend-driven Task Management System designed to streamline employee task allocation, progress tracking, collaboration and access management within an organization.

The system provides secure authentication, role-based authorization, personalized task visibility, collaborative task sharing and a dedicated commenting system.

All backend operations can be accessed and tested through Swagger UI, while PostgreSQL provides persistent relational data storage.

---

## ✨ Key Features

### 🔐 Authentication & Security

- User registration with input validation.
- Secure password hashing.
- JWT-based authentication.
- Role-Based Access Control (RBAC).
- Super Admin-controlled user management.
- Dynamic role assignment.
- Protected API endpoints.

### 📋 Task Management

- Create, retrieve, update and delete tasks.
- Automatic task creator tracking.
- Automatic self-assignment for developers.
- Admin-controlled employee task allocation.
- Personalized task visibility.
- Detailed assignee information.
- Task filtering by field, username and progress.
- Numeric task status enumeration.

### 🤝 Task Sharing & Collaboration

- Share tasks with registered employees.
- Assign Editor or Viewer access.
- Task-specific permission validation.
- Shared tasks appear alongside personal tasks.
- Track who shared each task.
- Prevent unauthorized task reassignment.

### 💬 Comment Management

- Post comments on accessible tasks.
- Retrieve task-specific comments.
- Edit and delete personal comments.
- Super Admin comment moderation.
- Automatic comment author identification.
- Comment creation and modification timestamps.
- Nested comments within task API responses.

### 🗃️ Soft Deletion & Audit Tracking

- Soft deletion of users, tasks and comments.
- Preserve historical database records.
- Track deletion timestamps.
- Track the employee responsible for deletion.
- Automatic creation and modification timestamps.
- Exclude deleted records from normal API responses.

---

## 🏗️ System Architecture

```mermaid
flowchart TD
    A[Client / Swagger UI] --> B[FastAPI REST API]
    B --> C[JWT Authentication]
    C --> D[RBAC & Access Validation]

    D --> E[User Management]
    D --> F[Task Management]
    D --> G[Task Sharing]
    D --> H[Comment Management]

    E --> I[SQLAlchemy ORM]
    F --> I
    G --> I
    H --> I

    I --> J[(PostgreSQL Database)]
    K[Alembic Migrations] --> J
    L[pgAdmin 4] --> J
```

---

## 🛠️ Technology Stack

| Technology | Purpose |
|------------|---------|
| Python | Backend programming language |
| FastAPI | REST API development |
| PostgreSQL | Relational database |
| SQLAlchemy | Object Relational Mapping |
| Alembic | Database migrations |
| Pydantic | Request and response validation |
| JWT | Authentication and authorization |
| Uvicorn | ASGI application server |
| Swagger UI | Interactive API documentation |
| pgAdmin 4 | Database administration |
| VS Code | Development environment |
| Git & GitHub | Version control |

---

## 👥 Role-Based Access Control

The application supports four primary user roles.

| Permission | Viewer | Developer | Admin | Super Admin |
|------------|:------:|:---------:|:-----:|:-----------:|
| View accessible tasks | ✅ | ✅ | ✅ | ✅ |
| Create personal tasks | ❌ | ✅ | ✅ | ✅ |
| Edit assigned tasks | ❌ | ✅ | ✅ | ✅ |
| Assign tasks to others | ❌ | ❌ | ✅ | ✅ |
| Delete assigned tasks | ❌ | ❌ | ✅ | ✅ |
| Share assigned tasks | ✅ | ✅ | ✅ | ✅ |
| Comment on accessible tasks | ✅ | ✅ | ✅ | ✅ |
| View all employees' tasks | ❌ | ❌ | ❌ | ✅ |
| Create and manage users | ❌ | ❌ | ❌ | ✅ |
| Assign user roles | ❌ | ❌ | ❌ | ✅ |
| Delete users | ❌ | ❌ | ❌ | ✅ |

Task-specific Editor permissions may additionally allow editing shared tasks without granting administrative privileges.

### Task Sharing Permissions

| Permission | Shared Viewer | Shared Editor |
|------------|:-------------:|:-------------:|
| View shared task | ✅ | ✅ |
| Filter shared task | ✅ | ✅ |
| Edit task details | ❌ | ✅ |
| Update task progress | ❌ | ✅ |
| Post comments | ✅ | ✅ |
| Edit own comments | ✅ | ✅ |
| Delete own comments | ✅ | ✅ |
| Reassign task | ❌ | ❌ |
| Delete task | ❌ | ❌ |

---

## 📊 Task Status Management

Task progress is managed using integer-based enumeration.

| Status ID | Status | Description |
|:---------:|--------|-------------|
| 1 | 📝 To Do | Task is pending |
| 2 | ⚙️ Working on it | Task is in progress |
| 3 | ✅ Completed | Task has been completed |

The API accepts numeric status values and returns their corresponding human-readable labels.

---

## 📁 Project Structure

```text
TaskFlow-FastAPI/
│
├── app/
│   ├── __init__.py
│   ├── auth.py
│   ├── config.py
│   ├── database.py
│   ├── dependencies.py
│   ├── enums.py
│   ├── models.py
│   ├── schemas.py
│   ├── security.py
│   ├── role_routes.py
│   ├── task_routes.py
│   ├── share_routes.py
│   ├── comment_routes.py
│   ├── task_access.py
│   └── seed_superadmin.py
│
├── migrations/
│   ├── versions/
│   ├── env.py
│   └── script.py.mako
│
├── .env.example
├── .gitignore
├── alembic.ini
├── main.py
├── requirements.txt
└── README.md
```

---

## 🗄️ Database Architecture

The application consists of four primary relational database tables.

```mermaid
erDiagram
    USERS ||--o{ TASKS : assigned_to
    USERS ||--o{ TASKS : creates
    USERS ||--o{ TASK_SHARES : shares
    USERS ||--o{ TASK_SHARES : receives
    TASKS ||--o{ TASK_SHARES : contains
    TASKS ||--o{ TASK_COMMENTS : contains
    USERS ||--o{ TASK_COMMENTS : writes

    USERS {
        int id PK
        string first_name
        string last_name
        string email
        string password_hash
        string role
        boolean is_deleted
    }

    TASKS {
        int id PK
        string task_field
        string task_name
        text task_description
        int task_status
        int assigned_by_user_id FK
        int assigned_to_user_id FK
        boolean is_deleted
    }

    TASK_SHARES {
        int id PK
        int task_id FK
        int shared_by_user_id FK
        int shared_with_user_id FK
        string access
        boolean is_deleted
    }

    TASK_COMMENTS {
        int id PK
        int task_id FK
        int commented_by_user_id FK
        text comment
        datetime commented_at
        boolean is_deleted
    }
```

---

## 🌐 API Documentation

The API is organized into five primary modules.

### Authentication

- User registration and login.
- JWT token generation.
- Authenticated user details.
- Super Admin user creation.
- User management and soft deletion.

### Task Management

| Method | Endpoint | Description |
|--------|----------|-------------|
| POST | `/tasks` | Create a task |
| GET | `/tasks` | Retrieve accessible tasks |
| GET | `/tasks/{task_id}` | Retrieve a specific task |
| PATCH | `/tasks/{task_id}` | Update task details |
| DELETE | `/tasks/{task_id}` | Soft-delete a task |
| GET | `/tasks/deleted` | Retrieve deleted tasks |

### Task Sharing

- Share tasks with registered employees.
- Grant Editor or Viewer permissions.
- Manage task-specific sharing access.

### Comment Section

| Method | Endpoint | Description |
|--------|----------|-------------|
| POST | `/comments` | Create a comment |
| GET | `/comments/{task_id}` | Retrieve task comments |
| PATCH | `/comments/{comment_id}` | Edit a comment |
| DELETE | `/comments/{comment_id}` | Soft-delete a comment |

### Roles

| Method | Endpoint | Description |
|--------|----------|-------------|
| GET | `/roles` | Retrieve role permissions |
| PATCH | `/roles/users/{email}` | Assign a user role |

---

## ⚡ Getting Started

### 1. Clone the Repository

```bash
git clone https://github.com/YOUR_USERNAME/TaskFlow-FastAPI.git
cd TaskFlow-FastAPI
```

### 2. Create a Virtual Environment

```bash
python -m venv .venv
```

Activate on macOS/Linux:

```bash
source .venv/bin/activate
```

Activate on Windows:

```bash
.venv\Scripts\activate
```

### 3. Install Dependencies

```bash
pip install -r requirements.txt
```

### 4. Configure PostgreSQL

Create a PostgreSQL database using pgAdmin:

```sql
CREATE DATABASE task_management_db;
```

Create a `.env` file using the environment variables required by `app/config.py`.

Use your own database credentials and a strong, randomly generated JWT secret.

Never commit real credentials or JWT secrets to GitHub.

### 5. Apply Database Migrations

```bash
python -m alembic upgrade head
```

### 6. Initialize Super Admin

Configure the Super Admin credentials securely and run the project's Super Admin initialization script.

```bash
python -m app.seed_superadmin
```

### 7. Start the FastAPI Server

```bash
uvicorn main:app --reload
```

### 8. Access the Application

| Service | URL |
|---------|-----|
| API Server | http://127.0.0.1:8000 |
| Swagger UI | http://127.0.0.1:8000/docs |
| ReDoc | http://127.0.0.1:8000/redoc |

---

## 🧪 Example API Requests

### Create a Personal Task

```json
{
  "task_field": "Backend Development",
  "task_name": "Develop Authentication API",
  "task_description": "Implement secure JWT authentication.",
  "task_status": 1
}
```

The authenticated developer is automatically assigned the task.

### Share a Task

```json
{
  "task_id": 1,
  "shared_with": "employee@example.com",
  "access": "editor"
}
```

### Post a Comment

```json
{
  "task_id": 1,
  "comment": "Authentication module completed successfully."
}
```

### Example Task Response

```json
{
  "id": 1,
  "task_field": "Backend Development",
  "task_name": "Develop Authentication API",
  "task_status": 2,
  "task_status_name": "Working on it",
  "assigned_to": {
    "user_id": 2,
    "name": "Employee One",
    "username": "employee1@example.com",
    "email": "employee1@example.com"
  },
  "access": "editor",
  "shared_by": {
    "user_id": 2,
    "name": "Employee One",
    "username": "employee1@example.com",
    "email": "employee1@example.com"
  },
  "comments": [
    {
      "comment": "Authentication module completed.",
      "commented_by_name": "Employee Two",
      "commented_by": "employee2@example.com",
      "commented_at": "2026-12-30T10:30:00Z"
    }
  ],
  "is_deleted": false
}
```

---

## 🔒 Security Implementation

- JWT-based protected endpoints.
- Secure password hashing.
- Role-based authorization.
- Task-level access validation.
- Restricted administrative operations.
- Server-side request validation.
- Automatic authenticated-user tracking.
- Soft deletion and historical audit fields.
- Environment-based configuration.

---

## 📸 Project Screenshots

Screenshots to be added:

- Swagger UI – Authentication
- Swagger UI – Task Management
- Swagger UI – Task Sharing
- Swagger UI – Comment Section
- PostgreSQL Database Tables
- Role-Based Access Validation

---

## 🚧 Future Enhancements

- [ ] Email and in-app notifications
- [ ] Task priority and deadline management
- [ ] File attachments
- [ ] Task activity history
- [ ] Real-time updates using WebSockets
- [ ] Employee productivity dashboard
- [ ] Advanced analytics and reporting
- [ ] Redis caching
- [ ] Automated API testing with Pytest
- [ ] Docker containerization
- [ ] CI/CD using GitHub Actions
- [ ] Cloud deployment
- [ ] Interactive frontend dashboard

---

## 🎯 Learning Outcomes

This project demonstrates practical experience in:

- Backend system architecture
- RESTful API development
- Relational database design
- JWT authentication
- Role-based access control
- Database migrations
- Collaborative task management
- API security and validation
- Modular backend development

---

## 👨‍💻 Author

### Atulya Rajput

B.Tech – Computer Science & Engineering (Data Science)

Amity University, Noida

**Areas of Interest:** Backend Development, Data Science, Artificial Intelligence, Machine Learning and API Development.

---

<div align="center">

### ⭐ Star this repository if you find it useful!

**Designed & Developed by Atulya Rajput**

Built with Python, FastAPI and PostgreSQL.

</div>
