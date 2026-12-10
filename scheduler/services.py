from django.db.models import Count, QuerySet
from django.db.models.functions import Now

from .models import Task, TaskStatus


class OverdueTaskService:

    @staticmethod
    def eligible_tasks() -> QuerySet:
        return Task.objects.filter(
            status__in=[
                TaskStatus.PENDING,
                TaskStatus.IN_PROGRESS,
            ],
            due_date__lt=Now(),
        )

    @classmethod
    def count_eligible_tasks(cls) -> int:
        result = cls.eligible_tasks().aggregate(
            total=Count("id")
        )

        return result["total"]

    @classmethod
    def mark_overdue(cls) -> int:
        return cls.eligible_tasks().update(
            status=TaskStatus.OVERDUE,
            updated_at=Now(),
        )