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

* Create tasks
* Retrieve all tasks
* Retrieve a task by ID
* Update existing tasks
* Delete tasks
* Request validation
* Custom exception handling
* Automatic Swagger documentation
* RESTful API design

---

# Tech Stack

| Technology  | Purpose              |
| ----------- | -------------------- |
| Python 3.14 | Programming Language |
| FastAPI     | Web Framework        |
| Pydantic v2 | Data Validation      |
| Uvicorn     | ASGI Server          |

---

# Project Structure

```text
.
├── exception_handler.py
├── main.py
├── README.md
├── task_model.py
├── task_request_model.py
└── task_update_request.py
```

---

# Installation

## 1. Clone the repository

```bash
git clone https://github.com/ZRishu/CRUD_API_Internship_assignment.git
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

## 3. Install dependencies

```bash
pip install fastapi uvicorn
```

## 4. Run the API

```bash
uvicorn main:app --reload
```

Server will start at:

```text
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
  "error": "Task 99 not found"
}
```

---

# Learning Objectives

This project was built to learn:

* REST API fundamentals
* FastAPI routing
* CRUD operations
* Pydantic models
* Request validation
* HTTP status codes
* Exception handling
* Swagger/OpenAPI documentation
