import psycopg

from task_model import Task


class PostgresRepository:
    def __init__(self, database_url: str):
        self.database_url = database_url

    def list_tasks(self) -> list[Task]:
        with psycopg.connect(self.database_url) as connection:
            rows = connection.execute(
                "SELECT id, title, done FROM tasks ORDER BY id"
            ).fetchall()
        return [self._task_from_row(row) for row in rows]

    def get_task(self, task_id: int) -> Task | None:
        with psycopg.connect(self.database_url) as connection:
            row = connection.execute(
                "SELECT id, title, done FROM tasks WHERE id = %s",
                (task_id,),
            ).fetchone()
        return self._task_from_row(row) if row else None

    def create_task(self, title: str) -> Task:
        with psycopg.connect(self.database_url) as connection:
            row = connection.execute(
                """
                INSERT INTO tasks (title, done)
                VALUES (%s, FALSE)
                RETURNING id, title, done
                """,
                (title,),
            ).fetchone()
        if row is None:
            raise RuntimeError("Failed to create task")
        return self._task_from_row(row)

    def update_task(self, task_id: int, title: str, done: bool) -> Task | None:
        with psycopg.connect(self.database_url) as connection:
            row = connection.execute(
                """
                UPDATE tasks
                SET title = %s, done = %s
                WHERE id = %s
                RETURNING id, title, done
                """,
                (title, done, task_id),
            ).fetchone()
        return self._task_from_row(row) if row else None

    def delete_task(self, task_id: int) -> bool:
        with psycopg.connect(self.database_url) as connection:
            row = connection.execute(
                "DELETE FROM tasks WHERE id = %s RETURNING id",
                (task_id,),
            ).fetchone()
        return row is not None

    @staticmethod
    def _task_from_row(row: tuple[int, str, bool]) -> Task:
        return Task(id=row[0], title=row[1], done=row[2])