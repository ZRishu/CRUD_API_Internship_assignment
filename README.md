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

| Technology  | Purpose                |
| ----------- | ---------------------- |
| Python 3.14 | Programming Language   |
| FastAPI     | Web Framework          |
| Pydantic v2 | Data Validation        |
| Uvicorn     | ASGI Server            |
| Supabase    | Auth and Task Database |

---

# Database

Supabase provides the hosted PostgreSQL database. Run the contents of `init.sql` once in Supabase Dashboard > SQL Editor to create the empty `tasks` table; tasks are added through the API.

The API routes and their request/response behavior are unchanged. The local SQLite and Docker PostgreSQL calls were replaced by `SupabaseRepository`.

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

`.env` is gitignored. The committed `.env.example` contains the required Supabase settings.

Add the `SUPABASE_URL` and `SUPABASE_KEY` values from Supabase Dashboard > Project Settings > API to `.env`. The server initializes the Supabase client at startup and listens on port `3000` by default.

## 4. Start the API and database

```bash
docker compose up --build
```

Compose starts the FastAPI app using the hosted Supabase database. The application is available at:

```bash
http://127.0.0.1:3000
```

Swagger UI:

```text
http://127.0.0.1:3000/docs
```

ReDoc:

```text
http://127.0.0.1:3000/redoc
```

## Database setup

Run `init.sql` in Supabase Dashboard > SQL Editor before using the task endpoints. The publishable key can access the table through Supabase Data API after the table exists.

## Run the app

```bash
docker compose up --build
```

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
curl -i http://127.0.0.1:3000/tasks
```

Example output

```http
HTTP/1.1 200 OK
content-type: application/json

[]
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
