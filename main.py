from fastapi import Depends, FastAPI, HTTPException, Security, status, Response
from fastapi.responses import JSONResponse
from fastapi.security import HTTPAuthorizationCredentials, HTTPBearer
from supabase_auth.errors import AuthApiError
from typing import Any, cast

from auth_request_model import AuthRequest
from task_request_model import TaskRequest
from task_update_request import TaskUpdate
from exception_handler import exception_handlers
from dotenv import load_dotenv
from repository import SupabaseRepository
from supabase_client import create_supabase_client

app = FastAPI()
load_dotenv()
supabase = create_supabase_client()
repository = SupabaseRepository(supabase)
bearer_scheme = HTTPBearer(auto_error=False)

exception_handlers(app)


@app.exception_handler(HTTPException)
def http_exception_handler(request: Any, exception: HTTPException):
    return JSONResponse(
        status_code=exception.status_code,
        content={"error": exception.detail},
    )

print("Server running and connected to Supabase", flush=True)


@app.get("/")
def root():
    return {"name": "Task API", "version": "1.0", "endpoints": ["/tasks"]}


@app.get("/health")
def health():
    return {"status": "ok"}


@app.get("/public/info")
def public_info():
    return {"message": "Welcome stranger! This info is public."}


def get_current_user(
    credentials: HTTPAuthorizationCredentials | None = Security(bearer_scheme),
) -> Any:
    if credentials is None:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Access token required",
        )

    access_token = credentials.credentials.strip()
    if not access_token:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Access token required",
        )

    try:
        response = supabase.auth.get_user(access_token)
    except AuthApiError:
        raise HTTPException(status_code=401, detail="Invalid or expired token")

    auth_response = cast(Any, response)
    user = auth_response.user
    if user is None:
        raise HTTPException(status_code=401, detail="Invalid or expired token")

    return user


@app.get("/protected/profile")
def protected_profile(user: Any = Depends(get_current_user)):
    return {
        "id": user.id,
        "email": user.email,
        "created_at": user.created_at,
    }


@app.get("/protected/dashboard")
def protected_dashboard(user: Any = Depends(get_current_user)):
    return {"message": "Welcome to your dashboard", "user_id": user.id}


@app.post("/auth/logout", status_code=status.HTTP_204_NO_CONTENT)
def logout(user: Any = Depends(get_current_user)):
    supabase.auth.sign_out()
    return Response(status_code=status.HTTP_204_NO_CONTENT)


def _auth_error(request: AuthRequest) -> JSONResponse | None:
    if not request.email or not request.email.strip():
        return JSONResponse(status_code=400, content={"error": "Email is required"})
    if not request.password or not request.password.strip():
        return JSONResponse(
            status_code=400,
            content={"error": "Password is required"},
        )
    return None


def _serialize_user(user: object) -> dict:
    user_model = cast(Any, user)
    if hasattr(user, "model_dump"):
        return user_model.model_dump()
    if hasattr(user, "dict"):
        return user_model.dict()
    return {"user": str(user)}


@app.post("/auth/signup", status_code=status.HTTP_201_CREATED)
def signup(request: AuthRequest):
    validation_error = _auth_error(request)
    if validation_error:
        return validation_error
    assert request.email is not None
    assert request.password is not None

    try:
        response = supabase.auth.sign_up(
            {"email": request.email, "password": request.password}
        )
    except AuthApiError as e:
        print(f"Supabase signup error: {e}", flush=True)
        return JSONResponse(
            status_code=400,
            content={"error": "Unable to create account", "details": str(e)},
        )

    return {"user": _serialize_user(response.user)}


@app.post("/auth/login")
def login(request: AuthRequest):
    validation_error = _auth_error(request)
    if validation_error:
        return validation_error
    assert request.email is not None
    assert request.password is not None

    try:
        response = supabase.auth.sign_in_with_password(
            {"email": request.email, "password": request.password}
        )
    except AuthApiError as e:
        print(f"Supabase login error: {e}", flush=True)
        return JSONResponse(
            status_code=401,
            content={"error": "Invalid login credentials"},
        )

    if response.session is None:
        return JSONResponse(
            status_code=401,
            content={"error": "Invalid login credentials"},
        )

    return {
        "access_token": response.session.access_token,
        "refresh_token": response.session.refresh_token,
    }


@app.get(
    "/tasks",
    description="Retrieves a list of all available tasks."
)
def get_all_tasks():
    return repository.list_tasks()


@app.get(
    "/tasks/{id}",
    description="Retrieves a task using its unique ID."
)
def get_single_task(id: int, response: Response):
    task = repository.get_task(id)
    if task:
        return task

    response.status_code = status.HTTP_404_NOT_FOUND
    return {
        "error": "Task not found"
    }


@app.post(
    "/tasks",
    status_code=status.HTTP_201_CREATED,
    description="Creates a task and returns the created object."
)
def create_task(task_req: TaskRequest, response: Response):
    return repository.create_task(task_req.title)


@app.put(
    "/tasks/{id}",
    description="Updates the details of an existing task."
)
def update_task(id: int, task_req: TaskUpdate, response: Response):
    task = repository.update_task(id, task_req.title, task_req.done)
    if task:
        return task

    response.status_code = status.HTTP_404_NOT_FOUND
    return {
        "error": f"Task {id} not found"
    }


@app.delete(
    "/tasks/{id}",
    status_code=status.HTTP_204_NO_CONTENT,
    description="Deletes a task using its unique ID."
)
def delete_task(id: int, response: Response):
    if repository.delete_task(id):
        return

    response.status_code = status.HTTP_404_NOT_FOUND
    return {
        "error": f"Task {id} not found"
    }
