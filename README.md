# Secure To-Do API

A FastAPI task API backed by Supabase PostgreSQL and Supabase Auth. It demonstrates account registration, password login, JWT verification, protected routes, logout, RLS-backed CRUD, and interactive Swagger documentation.

<p align="center">
  <img src="https://github.com/user-attachments/assets/6cb03436-a8dd-44ff-82cb-7441307f729e" alt="Swagger UI showing the Authorize button and protected route lock icons" width="850">
</p>

## Features

- Supabase email/password authentication
- Bearer JWT verification through a reusable FastAPI dependency
- Public and protected endpoints
- Supabase PostgreSQL task persistence
- Row-level security enabled for the task table
- Swagger UI with an `Authorize` button
- Dockerized FastAPI runtime

## Stack

| Technology     | Purpose                                |
| -------------- | -------------------------------------- |
| Python 3.14    | Runtime                                |
| FastAPI        | API framework and OpenAPI generation   |
| Supabase       | Authentication and PostgreSQL database |
| Uvicorn        | ASGI server                            |
| Docker Compose | Local app runtime                      |

## Quick Start

### 1. Clone and configure

```bash
git clone https://github.com/LibreTurtle/CRUD_API_Internship_assignment.git
cd CRUD_API_Internship_assignment
cp .env.example .env
```

Edit `.env` with values from Supabase Dashboard > Project Settings > API:

```env
SUPABASE_URL=https://your-project-ref.supabase.co
SUPABASE_KEY=your-publishable-key
PORT=3000
```

Never commit `.env`, publishable keys, service-role keys, passwords, or JWTs. The repository ignores `.env`.

### 2. Initialize Supabase

Run `init.sql` in Supabase Dashboard > SQL Editor. It creates the empty `public.tasks` table. The current public CRUD API also needs Data API access and RLS policies for `anon` and `authenticated` roles; configure those policies in Supabase before creating tasks.

### 3. Start the API

```bash
docker compose up --build
```

The API is available at `http://127.0.0.1:3000`.

Swagger UI: `http://127.0.0.1:3000/docs`

ReDoc: `http://127.0.0.1:3000/redoc`

The container logs `Server running and connected to Supabase` when startup succeeds.

## API Reference

| Method | Endpoint               | Auth required | Description                                       |
| ------ | ---------------------- | ------------- | ------------------------------------------------- |
| POST   | `/auth/signup`         | No            | Register with email and password                  |
| POST   | `/auth/login`          | No            | Return access and refresh tokens                  |
| POST   | `/auth/logout`         | Yes           | Sign out the verified session                     |
| GET    | `/public/info`         | No            | Return public information                         |
| GET    | `/protected/profile`   | Yes           | Return verified user ID, email, and creation time |
| GET    | `/protected/dashboard` | Yes           | Return protected dashboard data                   |
| GET    | `/tasks`               | No\*          | List tasks                                        |
| GET    | `/tasks/{id}`          | No\*          | Get one task                                      |
| POST   | `/tasks`               | No\*          | Create a task                                     |
| PUT    | `/tasks/{id}`          | No\*          | Update a task                                     |
| DELETE | `/tasks/{id}`          | No\*          | Delete a task                                     |

`No*` reflects the current public task-route configuration. Supabase RLS policies should be tightened to authenticated users and row ownership when task ownership is introduced.

## Authentication Example

Create an account:

```bash
curl -i -X POST http://127.0.0.1:3000/auth/signup \
  -H 'Content-Type: application/json' \
  -d '{"email":"your-real-email@example.com","password":"password123"}'
```

Log in and copy the returned `access_token`:

```bash
curl -i -X POST http://127.0.0.1:3000/auth/login \
  -H 'Content-Type: application/json' \
  -d '{"email":"your-real-email@example.com","password":"password123"}'
```

Call a protected route:

```bash
curl -i http://127.0.0.1:3000/protected/profile \
  -H 'Authorization: Bearer <access-token>'
```

In Swagger, click `Authorize`, enter the token, and use `Try it out` on the locked routes. Do not paste real tokens into source files or README content.

## Project Layout

```text
.
├── auth_request_model.py
├── docker-compose.yml
├── Dockerfile
├── exception_handler.py
├── init.sql
├── main.py
├── repository.py
├── requirements.txt
├── supabase_client.py
├── task_model.py
├── task_request_model.py
└── task_update_request.py
```

## Validation

```bash
docker compose config --quiet
curl http://127.0.0.1:3000/health
```

Expected health response:

```json
{ "status": "ok" }
```
