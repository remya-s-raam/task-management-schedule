from django.db import models


class TaskStatus(models.TextChoices):
    PENDING = "PENDING", "Pending"
    IN_PROGRESS = "IN_PROGRESS", "In Progress"
    DONE = "DONE", "Done"
    OVERDUE = "OVERDUE", "Overdue"
    CLOSED = "CLOSED", "Closed"


class Task(models.Model):
    id = models.BigAutoField(primary_key=True)

    status = models.CharField(
        max_length=20,
        choices=TaskStatus.choices,
    )

    due_date = models.DateTimeField()

    updated_at = models.DateTimeField(
        null=True,
    )

    class Meta:
        managed = False
        db_table = "tasks"

    def __str__(self):
        return f"Task {self.pk}: {self.status}"