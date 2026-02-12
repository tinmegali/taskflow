"""Business logic layer for TaskFlow."""

from typing import Optional

from .config import get_db_path
from .models import Priority, Task
from .repository import TaskRepository


class TaskService:
    def __init__(self, repository: Optional[TaskRepository] = None):
        self.repository = repository or TaskRepository(get_db_path())

    def create_task(self, title: str, priority: str = "medium") -> Task:
        priority_enum = Priority(priority.lower())
        return self.repository.create(title, priority_enum)

    def list_tasks(self, show_completed: bool = True) -> list[Task]:
        return self.repository.get_all(include_done=show_completed)

    def complete_task(self, task_id: int) -> Optional[Task]:
        task = self.repository.get_by_id(task_id)
        if not task:
            return None
        task.complete()
        self.repository.update(task)
        return task

    def delete_task(self, task_id: int) -> bool:
        return self.repository.delete(task_id)

    def get_task(self, task_id: int) -> Optional[Task]:
        return self.repository.get_by_id(task_id)
