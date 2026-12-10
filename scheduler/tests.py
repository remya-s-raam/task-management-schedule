from datetime import timedelta
from io import StringIO

from django.core.management import call_command
from django.db import connection
from django.test import TransactionTestCase
from django.utils import timezone

from .models import Task, TaskStatus
from .services import OverdueTaskService


class OverdueTaskTests(TransactionTestCase):

    def setUp(self):
        super().setUp()

        if connection.vendor != "sqlite":
            raise RuntimeError(
                "These tests require the isolated SQLite database."
            )

        with connection.schema_editor() as editor:
            editor.create_model(Task)

    def tearDown(self):
        with connection.schema_editor() as editor:
            editor.delete_model(Task)

        super().tearDown()

    def create_task(self, status, overdue=True):
        now = timezone.now()

        deadline = (
            now - timedelta(days=1)
            if overdue
            else now + timedelta(days=1)
        )

        return Task.objects.create(
            status=status,
            due_date=deadline,
            updated_at=now - timedelta(days=2),
        )

    def test_past_due_pending_task_becomes_overdue(self):
        task = self.create_task(TaskStatus.PENDING)
        original_timestamp = task.updated_at

        updated = OverdueTaskService.mark_overdue()

        task.refresh_from_db()

        self.assertEqual(updated, 1)
        self.assertEqual(task.status, TaskStatus.OVERDUE)
        self.assertGreater(task.updated_at, original_timestamp)

    def test_past_due_in_progress_task_becomes_overdue(self):
        task = self.create_task(TaskStatus.IN_PROGRESS)

        updated = OverdueTaskService.mark_overdue()

        task.refresh_from_db()

        self.assertEqual(updated, 1)
        self.assertEqual(task.status, TaskStatus.OVERDUE)

    def test_future_tasks_remain_unchanged(self):
        pending = self.create_task(
            TaskStatus.PENDING,
            overdue=False,
        )

        in_progress = self.create_task(
            TaskStatus.IN_PROGRESS,
            overdue=False,
        )

        updated = OverdueTaskService.mark_overdue()

        pending.refresh_from_db()
        in_progress.refresh_from_db()

        self.assertEqual(updated, 0)
        self.assertEqual(pending.status, TaskStatus.PENDING)
        self.assertEqual(
            in_progress.status,
            TaskStatus.IN_PROGRESS,
        )

    def test_completed_task_remains_done(self):
        task = self.create_task(TaskStatus.DONE)
        original_timestamp = task.updated_at

        updated = OverdueTaskService.mark_overdue()

        task.refresh_from_db()

        self.assertEqual(updated, 0)
        self.assertEqual(task.status, TaskStatus.DONE)
        self.assertEqual(task.updated_at, original_timestamp)

    def test_closed_task_remains_closed(self):
        task = self.create_task(TaskStatus.CLOSED)

        updated = OverdueTaskService.mark_overdue()

        task.refresh_from_db()

        self.assertEqual(updated, 0)
        self.assertEqual(task.status, TaskStatus.CLOSED)

    def test_already_overdue_task_is_not_modified(self):
        task = self.create_task(TaskStatus.OVERDUE)
        original_timestamp = task.updated_at

        updated = OverdueTaskService.mark_overdue()

        task.refresh_from_db()

        self.assertEqual(updated, 0)
        self.assertEqual(task.status, TaskStatus.OVERDUE)
        self.assertEqual(task.updated_at, original_timestamp)

    def test_processing_is_idempotent(self):
        self.create_task(TaskStatus.PENDING)
        self.create_task(TaskStatus.IN_PROGRESS)

        first_run = OverdueTaskService.mark_overdue()
        second_run = OverdueTaskService.mark_overdue()

        self.assertEqual(first_run, 2)
        self.assertEqual(second_run, 0)

    def test_dry_run_does_not_modify_tasks(self):
        task = self.create_task(TaskStatus.PENDING)

        output = StringIO()

        call_command(
            "mark_overdue_tasks",
            "--dry-run",
            stdout=output,
        )

        task.refresh_from_db()

        self.assertEqual(task.status, TaskStatus.PENDING)
        self.assertIn(
            "1 task(s) eligible",
            output.getvalue(),
        )

    def test_management_command_updates_tasks(self):
        task = self.create_task(TaskStatus.PENDING)

        output = StringIO()

        call_command(
            "mark_overdue_tasks",
            stdout=output,
        )

        task.refresh_from_db()

        self.assertEqual(task.status, TaskStatus.OVERDUE)
        self.assertIn(
            "1 task(s) marked as OVERDUE",
            output.getvalue(),
        )