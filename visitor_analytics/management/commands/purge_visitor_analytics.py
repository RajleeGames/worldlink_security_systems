from datetime import timedelta

from django.conf import settings
from django.core.management.base import BaseCommand
from django.utils import timezone

from visitor_analytics.models import WebsiteVisitor


class Command(BaseCommand):
    help = (
        "Delete WorldLink website visitor analytics older "
        "than the configured retention period."
    )

    def add_arguments(self, parser):
        parser.add_argument(
            "--days",
            type=int,
            default=None,
            help=(
                "Override WORLDLINK_ANALYTICS_RETENTION_DAYS "
                "for this run."
            ),
        )
        parser.add_argument(
            "--dry-run",
            action="store_true",
            help=(
                "Show how many visitor records would be "
                "deleted without deleting them."
            ),
        )

    def handle(self, *args, **options):
        days = (
            options["days"]
            if options["days"] is not None
            else getattr(
                settings,
                "WORLDLINK_ANALYTICS_RETENTION_DAYS",
                90,
            )
        )

        if days < 1:
            self.stderr.write(
                self.style.ERROR(
                    "Retention days must be at least 1."
                )
            )
            return

        cutoff = timezone.now() - timedelta(days=days)
        queryset = WebsiteVisitor.objects.filter(
            last_seen__lt=cutoff
        )
        count = queryset.count()

        if options["dry_run"]:
            self.stdout.write(
                f"Would delete {count} website visitor "
                f"record(s) older than {days} day(s)."
            )
            return

        deleted, _ = queryset.delete()

        self.stdout.write(
            self.style.SUCCESS(
                f"Deleted {deleted} analytics record(s) "
                f"older than {days} day(s)."
            )
        )
