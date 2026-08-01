import re

from django.conf import settings
from django.db import models
from django.utils import timezone


class Inquiry(models.Model):
    SERVICE_CHOICES = [
        ("cctv", "CCTV & surveillance"),
        ("networking", "Networking infrastructure"),
        ("access_control", "Access control"),
        ("software", "Software development"),
        ("electric_fence", "Electric fence & alarms"),
        ("gps", "GPS tracking & automation"),
        ("other", "Other"),
    ]

    STATUS_CHOICES = [
        ("new", "New"),
        ("contacted", "Contacted"),
        ("site_assessment", "Site assessment"),
        ("quotation_preparation", "Quotation preparation"),
        ("quoted", "Quotation sent"),
        ("accepted", "Accepted"),
        ("rejected", "Rejected"),
        ("in_progress", "In progress"),
        ("completed", "Completed"),
        ("closed", "Closed"),
    ]

    PRIORITY_CHOICES = [
        ("low", "Low"),
        ("normal", "Normal"),
        ("high", "High"),
        ("urgent", "Urgent"),
    ]

    TERMINAL_STATUSES = {"rejected", "completed", "closed"}

    name = models.CharField(max_length=120)
    company = models.CharField(max_length=160, blank=True)
    phone = models.CharField(max_length=40)
    email = models.EmailField(blank=True)
    service = models.CharField(
        max_length=40,
        choices=SERVICE_CHOICES,
    )
    location = models.CharField(max_length=160, blank=True)
    message = models.TextField()
    status = models.CharField(
        max_length=30,
        choices=STATUS_CHOICES,
        default="new",
        db_index=True,
    )
    priority = models.CharField(
        max_length=20,
        choices=PRIORITY_CHOICES,
        default="normal",
        db_index=True,
    )
    assigned_to = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.SET_NULL,
        null=True,
        blank=True,
        related_name="assigned_worldlink_inquiries",
    )
    follow_up_at = models.DateTimeField(
        null=True,
        blank=True,
    )
    last_contacted_at = models.DateTimeField(
        null=True,
        blank=True,
        editable=False,
    )

    # Kept for compatibility with older records and migrations.
    is_contacted = models.BooleanField(default=False, editable=False)
    client_ip = models.GenericIPAddressField(
        null=True,
        blank=True,
        editable=False,
    )
    user_agent = models.CharField(
        max_length=300,
        blank=True,
        editable=False,
    )
    team_email_sent_at = models.DateTimeField(
        null=True,
        blank=True,
        editable=False,
    )
    customer_email_sent_at = models.DateTimeField(
        null=True,
        blank=True,
        editable=False,
    )
    sms_sent_at = models.DateTimeField(
        null=True,
        blank=True,
        editable=False,
    )
    customer_sms_sent_at = models.DateTimeField(
        null=True,
        blank=True,
        editable=False,
    )
    last_notification_attempt_at = models.DateTimeField(
        null=True,
        blank=True,
        editable=False,
    )
    notification_error = models.TextField(blank=True, editable=False)
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        ordering = ["-created_at"]
        verbose_name = "Enquiry"
        verbose_name_plural = "Enquiries"
        indexes = [
            models.Index(
                fields=["service", "created_at"],
                name="inquiry_service_created_idx",
            ),
            models.Index(
                fields=["status", "created_at"],
                name="inquiry_status_created_idx",
            ),
            models.Index(
                fields=["priority", "created_at"],
                name="inquiry_priority_created_idx",
            ),
            models.Index(
                fields=["assigned_to", "status"],
                name="inquiry_assignee_status_idx",
            ),
        ]

    def save(self, *args, **kwargs):
        if self.status == "new" and self.is_contacted:
            self.status = "contacted"

        self.is_contacted = self.status != "new"
        super().save(*args, **kwargs)

    @property
    def reference(self):
        if not self.pk:
            return "WL-PENDING"
        return f"WL-{self.pk:06d}"

    @property
    def has_notification_error(self):
        return bool(self.notification_error.strip())

    @property
    def is_overdue(self):
        return bool(
            self.follow_up_at
            and self.follow_up_at < timezone.now()
            and self.status not in self.TERMINAL_STATUSES
        )

    @property
    def whatsapp_phone(self):
        return re.sub(r"\D", "", self.phone or "")

    @property
    def assigned_name(self):
        if not self.assigned_to:
            return "Unassigned"
        return (
            self.assigned_to.get_full_name().strip()
            or self.assigned_to.email
            or self.assigned_to.username
        )

    def mark_notification_attempt(self):
        self.last_notification_attempt_at = timezone.now()

    def __str__(self):
        return (
            f"{self.reference} — {self.name} — "
            f"{self.get_service_display()}"
        )


class InquiryActivity(models.Model):
    TYPE_CHOICES = [
        ("created", "Created"),
        ("note", "Internal note"),
        ("workflow", "Workflow update"),
        ("contact", "Customer contact"),
        ("notification", "Notification"),
    ]

    inquiry = models.ForeignKey(
        Inquiry,
        on_delete=models.CASCADE,
        related_name="activities",
    )
    actor = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.SET_NULL,
        null=True,
        blank=True,
        related_name="worldlink_inquiry_activities",
    )
    activity_type = models.CharField(
        max_length=30,
        choices=TYPE_CHOICES,
        default="note",
        db_index=True,
    )
    title = models.CharField(max_length=180)
    detail = models.TextField(blank=True)
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        ordering = ["-created_at", "-id"]
        verbose_name = "Enquiry activity"
        verbose_name_plural = "Enquiry activities"
        indexes = [
            models.Index(
                fields=["inquiry", "created_at"],
                name="inquiry_activity_created_idx",
            )
        ]

    @property
    def actor_name(self):
        if not self.actor:
            return "WorldLink system"
        return (
            self.actor.get_full_name().strip()
            or self.actor.email
            or self.actor.username
        )

    def __str__(self):
        return f"{self.inquiry.reference} — {self.title}"
