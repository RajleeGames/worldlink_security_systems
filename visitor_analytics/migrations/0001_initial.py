import uuid

import django.db.models.deletion
from django.db import migrations, models


class Migration(migrations.Migration):

    initial = True

    dependencies = []

    operations = [
        migrations.CreateModel(
            name="WebsiteVisitor",
            fields=[
                (
                    "id",
                    models.BigAutoField(
                        auto_created=True,
                        primary_key=True,
                        serialize=False,
                        verbose_name="ID",
                    ),
                ),
                (
                    "visitor_id",
                    models.UUIDField(
                        db_index=True,
                        default=uuid.uuid4,
                        editable=False,
                        unique=True,
                    ),
                ),
                (
                    "ip_address",
                    models.GenericIPAddressField(
                        blank=True,
                        db_index=True,
                        null=True,
                    ),
                ),
                (
                    "country_code",
                    models.CharField(
                        blank=True,
                        db_index=True,
                        max_length=2,
                    ),
                ),
                (
                    "user_agent",
                    models.TextField(blank=True),
                ),
                (
                    "browser",
                    models.CharField(
                        blank=True,
                        db_index=True,
                        max_length=80,
                    ),
                ),
                (
                    "operating_system",
                    models.CharField(
                        blank=True,
                        max_length=80,
                    ),
                ),
                (
                    "device_type",
                    models.CharField(
                        choices=[
                            ("desktop", "Desktop"),
                            ("mobile", "Mobile"),
                            ("tablet", "Tablet"),
                            ("other", "Other"),
                        ],
                        db_index=True,
                        default="other",
                        max_length=16,
                    ),
                ),
                (
                    "landing_path",
                    models.CharField(
                        blank=True,
                        max_length=500,
                    ),
                ),
                (
                    "last_path",
                    models.CharField(
                        blank=True,
                        max_length=500,
                    ),
                ),
                (
                    "initial_referrer",
                    models.CharField(
                        blank=True,
                        max_length=1000,
                    ),
                ),
                (
                    "pageview_count",
                    models.PositiveIntegerField(
                        default=0
                    ),
                ),
                (
                    "first_seen",
                    models.DateTimeField(
                        auto_now_add=True,
                        db_index=True,
                    ),
                ),
                (
                    "last_seen",
                    models.DateTimeField(
                        auto_now=True,
                        db_index=True,
                    ),
                ),
            ],
            options={
                "verbose_name": "Website visitor",
                "verbose_name_plural": "Website visitors",
                "ordering": ["-last_seen"],
            },
        ),
        migrations.CreateModel(
            name="PageView",
            fields=[
                (
                    "id",
                    models.BigAutoField(
                        auto_created=True,
                        primary_key=True,
                        serialize=False,
                        verbose_name="ID",
                    ),
                ),
                (
                    "path",
                    models.CharField(
                        db_index=True,
                        max_length=500,
                    ),
                ),
                (
                    "referrer",
                    models.CharField(
                        blank=True,
                        max_length=1000,
                    ),
                ),
                (
                    "status_code",
                    models.PositiveSmallIntegerField(
                        default=200
                    ),
                ),
                (
                    "viewed_at",
                    models.DateTimeField(
                        auto_now_add=True,
                        db_index=True,
                    ),
                ),
                (
                    "visitor",
                    models.ForeignKey(
                        on_delete=django.db.models.deletion.CASCADE,
                        related_name="page_views",
                        to="visitor_analytics.websitevisitor",
                    ),
                ),
            ],
            options={
                "verbose_name": "Page view",
                "verbose_name_plural": "Page views",
                "ordering": ["-viewed_at"],
            },
        ),
        migrations.AddIndex(
            model_name="websitevisitor",
            index=models.Index(
                fields=["-last_seen"],
                name="va_visitor_lastseen_idx",
            ),
        ),
        migrations.AddIndex(
            model_name="websitevisitor",
            index=models.Index(
                fields=["country_code", "-last_seen"],
                name="va_country_lastseen_idx",
            ),
        ),
        migrations.AddIndex(
            model_name="websitevisitor",
            index=models.Index(
                fields=["device_type", "-last_seen"],
                name="va_device_lastseen_idx",
            ),
        ),
        migrations.AddIndex(
            model_name="pageview",
            index=models.Index(
                fields=["visitor", "-viewed_at"],
                name="va_page_visitor_time_idx",
            ),
        ),
        migrations.AddIndex(
            model_name="pageview",
            index=models.Index(
                fields=["-viewed_at"],
                name="va_page_time_idx",
            ),
        ),
    ]
