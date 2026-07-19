from fastapi import FastAPI, status, Response
from task_model import Task
from task_request_model import TaskRequest
from exception_handler import exception_handlers

app = FastAPI()

exception_handlers(app)

@app.get("/")
def root():
    return { "name": "Task API", "version": "1.0", "endpoints": ["/tasks"] }

@app.get("/health")
def health():
    return { "status": "ok" }

tasks = [
    Task(id = 1, title = "homework", done = True),
    Task(id = 2, title = "shopping", done = False),
    Task(id = 3, title = "cleaning", done = False)
]

@app.get("/tasks", status_code = status.HTTP_200_OK)
def get_all_tasks():
    return tasks

@app.get("/tasks/{id}", status_code = status.HTTP_200_OK)
def get_single_task(id: int, response: Response):
    for task in tasks: 
        if id == task.id:
            return task

    response.status_code = status.HTTP_404_NOT_FOUND
    return { 
        "error": f"Task {id} not found"
    }

@app.post("/tasks", status_code = status.HTTP_201_CREATED)
def create_task(task_req: TaskRequest, response: Response):
    next_id = max(task.id for task in tasks) + 1
    task = Task(id = next_id, title = task_req.title, done = False)
    tasks.append(task)
    return task