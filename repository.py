from collections.abc import Mapping
from typing import Any, cast

from supabase import Client
from task_model import Task


class SupabaseRepository:
    def __init__(self, client: Client):
        self.client = client

    def list_tasks(self) -> list[Task]:
        result = self.client.table("tasks").select("id, title, done").order(
            "id"
        ).execute()
        rows = cast(list[Mapping[str, Any]], result.data or [])
        return [self._task_from_row(row) for row in rows]

    def get_task(self, task_id: int) -> Task | None:
        result = (
            self.client.table("tasks")
            .select("id, title, done")
            .eq("id", task_id)
            .execute()
        )
        rows = cast(list[Mapping[str, Any]], result.data or [])
        row = rows[0] if rows else None
        return self._task_from_row(row) if row else None

    def create_task(self, title: str) -> Task:
        result = (
            self.client.table("tasks")
            .insert({"title": title, "done": False})
            .select("id, title, done")
            .execute()
        )
        rows = cast(list[Mapping[str, Any]], result.data or [])
        if not rows:
            raise RuntimeError("Failed to create task")
        return self._task_from_row(rows[0])

    def update_task(self, task_id: int, title: str, done: bool) -> Task | None:
        result = (
            self.client.table("tasks")
            .update({"title": title, "done": done})
            .eq("id", task_id)
            .select("id, title, done")
            .execute()
        )
        rows = cast(list[Mapping[str, Any]], result.data or [])
        row = rows[0] if rows else None
        return self._task_from_row(row) if row else None

    def delete_task(self, task_id: int) -> bool:
        result = (
            self.client.table("tasks")
            .delete()
            .eq("id", task_id)
            .select("id")
            .execute()
        )
        rows = cast(list[Mapping[str, Any]], result.data or [])
        return bool(rows)

    @staticmethod
    def _task_from_row(row: Mapping[str, Any]) -> Task:
        return Task(
            id=int(row["id"]),
            title=str(row["title"]),
            done=bool(row["done"]),
        )