# # To-Do CRUD API

<p align="center">

  <img src="https://github.com/user-attachments/assets/69c3f2fe-8393-46d8-981b-2266f586785b" alt="Swagger UI" width="850">

</p>

<p align="center">

A beginner-friendly RESTful To-Do API built with <strong>FastAPI</strong> to learn modern backend development concepts such as CRUD operations, request validation, HTTP status codes, exception handling, and automatic API documentation.

</p>

<p align="center">

  <img src="https://img.shields.io/badge/Python-3.14-blue?style=for-the-badge&logo=python">

  <img src="https://img.shields.io/badge/FastAPI-Latest-009688?style=for-the-badge&logo=fastapi">

  <img src="https://img.shields.io/badge/Pydantic-v2-E92063?style=for-the-badge">

  <img src="https://img.shields.io/badge/License-MIT-green?style=for-the-badge">

</p>

---

# Features

- Create tasks
- Retrieve all tasks
- Retrieve a task by ID
- Update existing tasks
- Delete tasks
- Request validation
- Custom exception handling
- Automatic Swagger documentation
- RESTful API design

---

# Tech Stack

| Technology  | Purpose              |
| ----------- | -------------------- |
| Python 3.14 | Programming Language |
| FastAPI     | Web Framework        |
| Pydantic v2 | Data Validation      |
| Uvicorn     | ASGI Server          |
| PostgreSQL  | Task Database        |

---

# Database

PostgreSQL 18 runs in Docker with the named `postgres_data` volume, so task rows survive container restarts. The database creates the `tasks` table and three example tasks from `init.sql` on first initialization. The volume is mounted at `/var/lib/postgresql`, the layout required by the PostgreSQL 18 image.

The API routes and their request/response behavior are unchanged. The SQLite calls were replaced by `PostgresRepository`; no service layer existed in the original project, so there was no service code to modify.

## Database Viewer

<img src="https://github.com/user-attachments/assets/0730f613-98d6-4e05-82b7-5e545c46de02" alt="DB Screenshot" width="850" />

## Example SQL Query

```sql
SELECT * FROM tasks WHERE done = TRUE;
```

This query lists all completed tasks.

---

# Project Structure

```text
.
├── exception_handler.py
├── init.sql
├── main.py
├── repository.py
├── README.md
├── docker-compose.yml
├── Dockerfile
├── requirements.txt
├── task_model.py
├── task_request_model.py
└── task_update_request.py
```

---

# Installation

## 1. Clone the repository

```bash
git clone https://github.com/LibreTurtle/CRUD_API_Internship_assignment.git
cd CRUD_API_Internship_assignment
```

## 2. Create a virtual environment

```bash
python -m venv .venv
```

Linux/macOS

```bash
source .venv/bin/activate
```

Windows

```bash
.venv\Scripts\activate
```

## 3. Configure the environment

```bash
cp .env.example .env
```

`.env` is gitignored. The committed `.env.example` contains the local development values used by Compose.

## 4. Start the API and database

```bash
docker compose up --build
```

Compose starts PostgreSQL first, waits for its health check, then starts FastAPI. The application is available at:

```bash
http://127.0.0.1:8000
```

Swagger UI:

```text
http://127.0.0.1:8000/docs
```

ReDoc:

```text
http://127.0.0.1:8000/redoc
```

To run only the app directly against the Compose database, override the host because `db` is the Compose service name:

```bash
POSTGRES_HOST=localhost \
  .venv/bin/uvicorn main:app --reload
```

## Persistence check

The persistence check was performed with the stack running:

```bash
curl -X POST http://127.0.0.1:8000/tasks \
  -H 'Content-Type: application/json' \
  -d '{"title":"survives restart"}'
docker compose restart app db
docker compose up -d --wait
curl http://127.0.0.1:8000/tasks
```

The `postgres18 survives restart` row was still present after both containers restarted and became healthy. The named `postgres_data` volume is what preserves it.

To completely reset the local database and re-run `init.sql`:

```bash
docker compose down -v --remove-orphans
docker compose up --build -d --wait
```

The reset deletes local database data intentionally.

---

# API Endpoints

| Method | Endpoint      | Description             |
| ------ | ------------- | ----------------------- |
| GET    | `/tasks`      | Get all tasks           |
| GET    | `/tasks/{id}` | Get a task by ID        |
| POST   | `/tasks`      | Create a new task       |
| PUT    | `/tasks/{id}` | Update an existing task |
| DELETE | `/tasks/{id}` | Delete a task           |

---

# Example Request

```bash
curl -i http://127.0.0.1:8000/tasks
```

Example output

```http
HTTP/1.1 200 OK
content-type: application/json

[
  {
    "id": 1,
    "title": "homework",
    "done": true
  },
  {
    "id": 2,
    "title": "shopping",
    "done": false
  },
  {
    "id": 3,
    "title": "cleaning",
    "done": false
  }
]
```

---

# Validation

The API validates incoming requests and returns meaningful error responses for invalid data.

Example:

```json
{
  "error": "Task not found"
}
```

---

# Learning Objectives

This project was built to learn:

- REST API fundamentals
- FastAPI routing
- CRUD operations
- Pydantic models
- Request validation
- HTTP status codes
- Exception handling
- Swagger/OpenAPI documentation
