"""Command-line interface for TaskFlow."""

import typer
from rich.console import Console
from rich.table import Table

from .models import Priority, Status
from .service import TaskService

app = typer.Typer(help="TaskFlow - A simple task manager")
console = Console()


def get_service() -> TaskService:
    return TaskService()


@app.command()
def add(
    title: str = typer.Argument(..., help="Task title"),
    priority: str = typer.Option(
        "medium", "--priority", "-p", help="Priority: low, medium, high"
    ),
):
    """Add a new task."""
    service = get_service()
    try:
        task = service.create_task(title, priority)
        console.print(f"[green]Created task #{task.id}:[/green] {task.title}")
    except ValueError as e:
        console.print(f"[red]Error:[/red] {e}")
        raise typer.Exit(1)


@app.command("list")
def list_tasks(
    all: bool = typer.Option(False, "--all", "-a", help="Include completed tasks"),
):
    """List all tasks."""
    service = get_service()
    tasks = service.list_tasks(show_completed=all)

    if not tasks:
        console.print("[yellow]No tasks found.[/yellow]")
        return

    table = Table(title="Tasks")
    table.add_column("ID", style="cyan", width=6)
    table.add_column("Title", style="white")
    table.add_column("Priority", width=8)
    table.add_column("Status", width=8)

    for task in tasks:
        priority_color = {"high": "red", "medium": "yellow", "low": "green"}
        status_icon = "✓" if task.is_done else "○"
        status_style = "dim" if task.is_done else ""

        table.add_row(
            str(task.id),
            task.title,
            f"[{priority_color[task.priority.value]}]{task.priority.value}[/]",
            f"[{status_style}]{status_icon}[/]",
        )

    console.print(table)


@app.command()
def complete(task_id: int = typer.Argument(..., help="Task ID to complete")):
    """Mark a task as complete."""
    service = get_service()
    task = service.complete_task(task_id)

    if task:
        console.print(f"[green]Completed:[/green] {task.title}")
    else:
        console.print(f"[red]Task #{task_id} not found[/red]")
        raise typer.Exit(1)


@app.command()
def delete(task_id: int = typer.Argument(..., help="Task ID to delete")):
    """Delete a task."""
    service = get_service()

    if service.delete_task(task_id):
        console.print(f"[green]Deleted task #{task_id}[/green]")
    else:
        console.print(f"[red]Task #{task_id} not found[/red]")
        raise typer.Exit(1)


if __name__ == "__main__":
    app()
