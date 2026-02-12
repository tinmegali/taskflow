"""Tests for TaskService."""

import tempfile
from pathlib import Path

import pytest

from taskflow.models import Priority, Status
from taskflow.repository import TaskRepository
from taskflow.service import TaskService


@pytest.fixture
def service():
    with tempfile.TemporaryDirectory() as tmpdir:
        db_path = Path(tmpdir) / "test.db"
        repo = TaskRepository(db_path)
        yield TaskService(repo)


def test_create_task(service):
    task = service.create_task("Buy milk", "high")

    assert task.id is not None
    assert task.title == "Buy milk"
    assert task.priority == Priority.HIGH
    assert task.status == Status.TODO


def test_list_tasks(service):
    service.create_task("Task 1")
    service.create_task("Task 2")

    tasks = service.list_tasks()

    assert len(tasks) == 2


def test_complete_task(service):
    task = service.create_task("Complete me")

    completed = service.complete_task(task.id)

    assert completed is not None
    assert completed.status == Status.DONE
    assert completed.completed_at is not None


def test_complete_nonexistent_task(service):
    result = service.complete_task(999)

    assert result is None


def test_delete_task(service):
    task = service.create_task("Delete me")

    result = service.delete_task(task.id)

    assert result is True
    assert service.get_task(task.id) is None


def test_delete_nonexistent_task(service):
    result = service.delete_task(999)

    assert result is False


def test_list_excludes_completed_by_default(service):
    task1 = service.create_task("Task 1")
    task2 = service.create_task("Task 2")
    service.complete_task(task1.id)

    active_tasks = service.list_tasks(show_completed=False)
    all_tasks = service.list_tasks(show_completed=True)

    assert len(active_tasks) == 1
    assert len(all_tasks) == 2
