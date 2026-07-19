from pydantic import BaseModel

class TaskUpdate(BaseModel):
    title: str
    done: bool