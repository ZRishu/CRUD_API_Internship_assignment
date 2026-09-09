from fastapi import FastAPI, status, Response
from task_request_model import TaskRequest
from task_update_request import TaskUpdate
from exception_handler import exception_handlers
from dotenv import load_dotenv
import os

from repository import PostgresRepository

app = FastAPI()
load_dotenv()
repository = PostgresRepository(
    "postgresql://{user}:{password}@{host}:{port}/{database}".format(
        user=os.environ["POSTGRES_USER"],
        password=os.environ["POSTGRES_PASSWORD"],
        host=os.environ["POSTGRES_HOST"],
        port=os.environ["POSTGRES_PORT"],
        database=os.environ["POSTGRES_DB"],
    )
)

exception_handlers(app)


@app.get("/")
def root():
    return {"name": "Task API", "version": "1.0", "endpoints": ["/tasks"]}


@app.get("/health")
def health():
    return {"status": "ok"}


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
