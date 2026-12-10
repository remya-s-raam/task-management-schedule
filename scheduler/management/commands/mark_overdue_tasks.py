from django.core.management.base import (
    BaseCommand,
    CommandError,
)
from django.db import DatabaseError
from django.utils import timezone

from scheduler.services import OverdueTaskService


class Command(BaseCommand):

    help = (
        "Mark pending and in-progress tasks "
        "as overdue when their deadlines have passed."
    )

    def add_arguments(self, parser):
        parser.add_argument(
            "--dry-run",
            action="store_true",
            help="Preview eligible tasks without updating them.",
        )

    def handle(self, *args, **options):
        timestamp = timezone.now().isoformat()

        try:
            if options["dry_run"]:
                count = (
                    OverdueTaskService
                    .count_eligible_tasks()
                )

                self.stdout.write(
                    self.style.WARNING(
                        f"[{timestamp}] DRY RUN: "
                        f"{count} task(s) eligible "
                        "for overdue processing."
                    )
                )

                return

            updated = OverdueTaskService.mark_overdue()

            self.stdout.write(
                self.style.SUCCESS(
                    f"[{timestamp}] SUCCESS: "
                    f"{updated} task(s) marked as OVERDUE."
                )
            )

        except DatabaseError as exc:
            raise CommandError(
                "Overdue processing failed. "
                "Check database connectivity and permissions."
            ) from exc