import uuid

from django.db import models


class WebsiteVisitor(models.Model):
    DEVICE_DESKTOP = "desktop"
    DEVICE_MOBILE = "mobile"
    DEVICE_TABLET = "tablet"
    DEVICE_OTHER = "other"

    DEVICE_CHOICES = [
        (DEVICE_DESKTOP, "Desktop"),
        (DEVICE_MOBILE, "Mobile"),
        (DEVICE_TABLET, "Tablet"),
        (DEVICE_OTHER, "Other"),
    ]

    visitor_id = models.UUIDField(
        default=uuid.uuid4,
        unique=True,
        editable=False,
        db_index=True,
    )
    ip_address = models.GenericIPAddressField(
        null=True,
        blank=True,
        db_index=True,
    )
    country_code = models.CharField(
        max_length=2,
        blank=True,
        db_index=True,
    )
    user_agent = models.TextField(blank=True)
    browser = models.CharField(
        max_length=80,
        blank=True,
        db_index=True,
    )
    operating_system = models.CharField(
        max_length=80,
        blank=True,
    )
    device_type = models.CharField(
        max_length=16,
        choices=DEVICE_CHOICES,
        default=DEVICE_OTHER,
        db_index=True,
    )
    landing_path = models.CharField(
        max_length=500,
        blank=True,
    )
    last_path = models.CharField(
        max_length=500,
        blank=True,
    )
    initial_referrer = models.CharField(
        max_length=1000,
        blank=True,
    )
    pageview_count = models.PositiveIntegerField(default=0)
    first_seen = models.DateTimeField(
        auto_now_add=True,
        db_index=True,
    )
    last_seen = models.DateTimeField(
        auto_now=True,
        db_index=True,
    )

    class Meta:
        ordering = ["-last_seen"]
        indexes = [
            models.Index(
                fields=["-last_seen"],
                name="va_visitor_lastseen_idx",
            ),
            models.Index(
                fields=["country_code", "-last_seen"],
                name="va_country_lastseen_idx",
            ),
            models.Index(
                fields=["device_type", "-last_seen"],
                name="va_device_lastseen_idx",
            ),
        ]
        verbose_name = "Website visitor"
        verbose_name_plural = "Website visitors"

    def __str__(self):
        return (
            f"{self.ip_address or 'Unknown IP'} · "
            f"{self.visitor_id}"
        )


class PageView(models.Model):
    visitor = models.ForeignKey(
        WebsiteVisitor,
        on_delete=models.CASCADE,
        related_name="page_views",
    )
    path = models.CharField(
        max_length=500,
        db_index=True,
    )
    referrer = models.CharField(
        max_length=1000,
        blank=True,
    )
    status_code = models.PositiveSmallIntegerField(default=200)
    viewed_at = models.DateTimeField(
        auto_now_add=True,
        db_index=True,
    )

    class Meta:
        ordering = ["-viewed_at"]
        indexes = [
            models.Index(
                fields=["visitor", "-viewed_at"],
                name="va_page_visitor_time_idx",
            ),
            models.Index(
                fields=["-viewed_at"],
                name="va_page_time_idx",
            ),
        ]
        verbose_name = "Page view"
        verbose_name_plural = "Page views"

    def __str__(self):
        return f"{self.path} · {self.viewed_at:%Y-%m-%d %H:%M}"
