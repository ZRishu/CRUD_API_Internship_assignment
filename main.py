from fastapi import FastAPI, status, Response
from task_model import Task
from task_request_model import TaskRequest
from task_update_request import TaskUpdate
from exception_handler import exception_handlers
import sqlite3
from pathlib import Path

app = FastAPI()
DB = Path(__file__).with_name("tasks.db")


def init_db():
    with sqlite3.connect(DB) as con:
        con.execute(
            """
            CREATE TABLE IF NOT EXISTS tasks (
                id INTEGER PRIMARY KEY,
                title TEXT NOT NULL,
                done BOOLEAN NOT NULL
            )
            """
        )

        task_count = con.execute("SELECT COUNT(*) FROM tasks").fetchone()[0]
        if task_count == 0:
            con.executemany(
                "INSERT INTO tasks (title, done) VALUES (?, ?)",
                [
                    ("homework", True),
                    ("shopping", False),
                    ("cleaning", False),
                ],
            )


def task_from_row(row):
    return Task(id=row[0], title=row[1], done=bool(row[2]))


init_db()

exception_handlers(app)

@app.get("/")
def root():
    return { "name": "Task API", "version": "1.0", "endpoints": ["/tasks"] }

@app.get("/health")
def health():
    return { "status": "ok" }

@app.get(
    "/tasks",
    description="Retrieves a list of all available tasks."
)
def get_all_tasks():
    with sqlite3.connect(DB) as con:
        rows = con.execute(
            "SELECT id, title, done FROM tasks ORDER BY id"
        ).fetchall()
    return [task_from_row(row) for row in rows]

@app.get(
    "/tasks/{id}",
    description="Retrieves a task using its unique ID."
)
def get_single_task(id: int, response: Response):
    with sqlite3.connect(DB) as con:
        row = con.execute(
            "SELECT id, title, done FROM tasks WHERE id = ?", (id,)
        ).fetchone()

    if row:
        return task_from_row(row)

    response.status_code = status.HTTP_404_NOT_FOUND
    return { 
        "error": "Task not found"
    }

@app.post(
    "/tasks", 
    status_code = status.HTTP_201_CREATED,
    description = "Creates a task and returns the created object."
)
def create_task(task_req: TaskRequest, response: Response):
    with sqlite3.connect(DB) as con:
        cursor = con.execute(
            "INSERT INTO tasks (title, done) VALUES (?, ?)",
            (task_req.title, False),
        )
        task_id = cursor.lastrowid
        if task_id is None:
            raise RuntimeError("Failed to create task")
    return Task(id=task_id, title=task_req.title, done=False)

@app.put(
    "/tasks/{id}",
    description="Updates the details of an existing task."
)
def update_task(id: int, task_req: TaskUpdate, response: Response):
    with sqlite3.connect(DB) as con:
        cursor = con.execute(
            "UPDATE tasks SET title = ?, done = ? WHERE id = ?",
            (task_req.title, task_req.done, id)
        )

    if cursor.rowcount:
        return Task(id=id, title=task_req.title, done=task_req.done)
        
    response.status_code = status.HTTP_404_NOT_FOUND
    return { 
        "error": f"Task {id} not found"
    }

@app.delete(
    "/tasks/{id}", 
    status_code = status.HTTP_204_NO_CONTENT,
    description="Deletes a task using its unique ID."
)
def delete_task(id: int, response: Response):
    with sqlite3.connect(DB) as con:
        cursor = con.execute("DELETE FROM tasks WHERE id = ?", (id,))

    if cursor.rowcount:
        return
    
    response.status_code = status.HTTP_404_NOT_FOUND
    return { 
        "error": f"Task {id} not found"
    }