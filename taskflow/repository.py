"""SQLite repository for task persistence."""

import sqlite3
from datetime import datetime
from pathlib import Path
from typing import Optional

from .models import Priority, Status, Task


class TaskRepository:
    def __init__(self, db_path: Path):
        self.db_path = db_path
        self._init_db()

    def _init_db(self) -> None:
        with self._get_connection() as conn:
            conn.execute("""
                CREATE TABLE IF NOT EXISTS tasks (
                    id INTEGER PRIMARY KEY AUTOINCREMENT,
                    title TEXT NOT NULL,
                    priority TEXT NOT NULL DEFAULT 'medium',
                    status TEXT NOT NULL DEFAULT 'todo',
                    created_at TEXT NOT NULL,
                    completed_at TEXT
                )
            """)
            conn.commit()

    def _get_connection(self) -> sqlite3.Connection:
        return sqlite3.connect(self.db_path)

    def _row_to_task(self, row: tuple) -> Task:
        return Task(
            id=row[0],
            title=row[1],
            priority=Priority(row[2]),
            status=Status(row[3]),
            created_at=datetime.fromisoformat(row[4]),
            completed_at=datetime.fromisoformat(row[5]) if row[5] else None,
        )

    def create(self, title: str, priority: Priority = Priority.MEDIUM) -> Task:
        created_at = datetime.now()
        with self._get_connection() as conn:
            cursor = conn.execute(
                "INSERT INTO tasks (title, priority, created_at) VALUES (?, ?, ?)",
                (title, priority.value, created_at.isoformat()),
            )
            conn.commit()
            task_id = cursor.lastrowid

        return Task(
            id=task_id,
            title=title,
            priority=priority,
            created_at=created_at,
        )

    def get_by_id(self, task_id: int) -> Optional[Task]:
        with self._get_connection() as conn:
            cursor = conn.execute("SELECT * FROM tasks WHERE id = ?", (task_id,))
            row = cursor.fetchone()
            return self._row_to_task(row) if row else None

    def get_all(self, include_done: bool = True) -> list[Task]:
        with self._get_connection() as conn:
            if include_done:
                cursor = conn.execute("SELECT * FROM tasks ORDER BY created_at DESC")
            else:
                cursor = conn.execute(
                    "SELECT * FROM tasks WHERE status = 'todo' ORDER BY created_at DESC"
                )
            return [self._row_to_task(row) for row in cursor.fetchall()]

    def update(self, task: Task) -> None:
        with self._get_connection() as conn:
            conn.execute(
                """UPDATE tasks 
                   SET title = ?, priority = ?, status = ?, completed_at = ?
                   WHERE id = ?""",
                (
                    task.title,
                    task.priority.value,
                    task.status.value,
                    task.completed_at.isoformat() if task.completed_at else None,
                    task.id,
                ),
            )
            conn.commit()

    def delete(self, task_id: int) -> bool:
        with self._get_connection() as conn:
            cursor = conn.execute("DELETE FROM tasks WHERE id = ?", (task_id,))
            conn.commit()
            return cursor.rowcount > 0
