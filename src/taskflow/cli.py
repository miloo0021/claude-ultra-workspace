import argparse
import sqlite3
from pathlib import Path


DEFAULT_DB = Path.home() / ".taskflow.db"


def connect(db_path: Path) -> sqlite3.Connection:
    connection = sqlite3.connect(db_path)
    connection.execute(
        """
        CREATE TABLE IF NOT EXISTS tasks (
            id INTEGER PRIMARY KEY,
            title TEXT NOT NULL,
            done INTEGER NOT NULL DEFAULT 0
        )
        """
    )
    return connection


def add_task(connection: sqlite3.Connection, title: str) -> int:
    cursor = connection.execute(
        "INSERT INTO tasks (title) VALUES (?)",
        (title,),
    )
    connection.commit()
    return int(cursor.lastrowid)


def list_tasks(connection: sqlite3.Connection) -> list[tuple[int, str, bool]]:
    rows = connection.execute(
        "SELECT id, title, done FROM tasks ORDER BY id"
    ).fetchall()
    return [(row[0], row[1], bool(row[2])) for row in rows]


def complete_task(connection: sqlite3.Connection, task_id: int) -> bool:
    cursor = connection.execute(
        "UPDATE tasks SET done = 1 WHERE id = ?",
        (task_id,),
    )
    connection.commit()
    return cursor.rowcount > 0


def delete_task(connection: sqlite3.Connection, task_id: int) -> bool:
    cursor = connection.execute(
        "DELETE FROM tasks WHERE id = ?",
        (task_id,),
    )
    connection.commit()
    return cursor.rowcount > 0


def build_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(
        prog="taskflow",
        description="Manage your local task list.",
    )
    subparsers = parser.add_subparsers(dest="command", required=True)

    add_parser = subparsers.add_parser("add", help="Add a task")
    add_parser.add_argument("title", help="Task title")

    subparsers.add_parser("list", help="List tasks")

    complete_parser = subparsers.add_parser("done", help="Mark a task complete")
    complete_parser.add_argument("id", type=int, help="Task ID")

    delete_parser = subparsers.add_parser("delete", help="Delete a task")
    delete_parser.add_argument("id", type=int, help="Task ID")
    return parser


def main(argv: list[str] | None = None) -> int:
    args = build_parser().parse_args(argv)
    with connect(DEFAULT_DB) as connection:
        if args.command == "add":
            task_id = add_task(connection, args.title)
            print(f"Added task {task_id}: {args.title}")
        elif args.command == "list":
            tasks = list_tasks(connection)
            if not tasks:
                print("No tasks yet.")
            for task_id, title, done in tasks:
                marker = "x" if done else " "
                print(f"[{marker}] {task_id}: {title}")
        elif args.command == "done":
            if complete_task(connection, args.id):
                print(f"Completed task {args.id}")
            else:
                print(f"Task {args.id} not found")
                return 1
        elif args.command == "delete":
            if delete_task(connection, args.id):
                print(f"Deleted task {args.id}")
            else:
                print(f"Task {args.id} not found")
                return 1
    return 0
