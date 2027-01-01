import sqlite3
import tempfile
import unittest
from pathlib import Path

from taskflow.cli import add_task, complete_task, delete_task, list_tasks


class TaskFlowTests(unittest.TestCase):
    def setUp(self) -> None:
        temp_dir = tempfile.TemporaryDirectory()
        self.addCleanup(temp_dir.cleanup)
        self.connection = sqlite3.connect(Path(temp_dir.name) / "tasks.db")
        self.connection.execute(
            """
            CREATE TABLE tasks (
                id INTEGER PRIMARY KEY,
                title TEXT NOT NULL,
                done INTEGER NOT NULL DEFAULT 0
            )
            """
        )

    def tearDown(self) -> None:
        self.connection.close()

    def test_add_and_list_task(self) -> None:
        task_id = add_task(self.connection, "Learn Python")
        self.assertEqual(list_tasks(self.connection), [(task_id, "Learn Python", False)])

    def test_complete_task(self) -> None:
        task_id = add_task(self.connection, "Write tests")
        self.assertTrue(complete_task(self.connection, task_id))
        self.assertEqual(list_tasks(self.connection)[0][2], True)

    def test_delete_task(self) -> None:
        task_id = add_task(self.connection, "Delete me")
        self.assertTrue(delete_task(self.connection, task_id))
        self.assertEqual(list_tasks(self.connection), [])


if __name__ == "__main__":
    unittest.main()
