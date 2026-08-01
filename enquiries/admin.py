from django.contrib import admin, messages
from django.utils import timezone

from .models import Inquiry, InquiryActivity
from .notifications import send_inquiry_notifications


class InquiryActivityInline(admin.TabularInline):
    model = InquiryActivity
    extra = 0
    can_delete = False
    readonly_fields = (
        "activity_type",
        "title",
        "detail",
        "actor",
        "created_at",
    )
    fields = readonly_fields
    ordering = ("-created_at",)

    def has_add_permission(self, request, obj=None):
        return False


@admin.register(Inquiry)
class InquiryAdmin(admin.ModelAdmin):
    list_display = (
        "reference_display",
        "name",
        "phone",
        "service",
        "priority",
        "assigned_to",
        "status",
        "team_email_status",
        "customer_email_status",
        "team_sms_status",
        "customer_sms_status",
        "created_at",
    )
    list_filter = (
        "status",
        "priority",
        "service",
        "assigned_to",
        "created_at",
        "team_email_sent_at",
        "customer_email_sent_at",
        "sms_sent_at",
        "customer_sms_sent_at",
    )
    list_editable = ("priority", "assigned_to", "status")
    search_fields = (
        "name",
        "company",
        "phone",
        "email",
        "location",
        "message",
    )
    readonly_fields = (
        "reference_display",
        "created_at",
        "updated_at",
        "client_ip",
        "user_agent",
        "last_contacted_at",
        "team_email_sent_at",
        "customer_email_sent_at",
        "sms_sent_at",
        "customer_sms_sent_at",
        "last_notification_attempt_at",
        "notification_error",
    )
    fieldsets = (
        (
            "Enquiry",
            {
                "fields": (
                    "reference_display",
                    "status",
                    "priority",
                    "assigned_to",
                    "follow_up_at",
                    "name",
                    "company",
                    "phone",
                    "email",
                    "service",
                    "location",
                    "message",
                )
            },
        ),
        (
            "Communication status",
            {
                "fields": (
                    "last_contacted_at",
                    "team_email_sent_at",
                    "customer_email_sent_at",
                    "sms_sent_at",
                    "customer_sms_sent_at",
                    "last_notification_attempt_at",
                    "notification_error",
                )
            },
        ),
        (
            "Technical information",
            {
                "classes": ("collapse",),
                "fields": (
                    "client_ip",
                    "user_agent",
                    "created_at",
                    "updated_at",
                ),
            },
        ),
    )
    actions = (
        "retry_missing_notifications",
        "mark_as_contacted",
        "mark_as_in_progress",
        "mark_as_completed",
    )
    inlines = [InquiryActivityInline]

    @admin.display(description="Reference", ordering="id")
    def reference_display(self, obj):
        return obj.reference if obj else "Saved after creation"

    @admin.display(boolean=True, description="Team email")
    def team_email_status(self, obj):
        return bool(obj.team_email_sent_at)

    @admin.display(boolean=True, description="Customer email")
    def customer_email_status(self, obj):
        return bool(obj.customer_email_sent_at) if obj.email else None

    @admin.display(boolean=True, description="Team SMS")
    def team_sms_status(self, obj):
        return bool(obj.sms_sent_at)

    @admin.display(boolean=True, description="Customer SMS")
    def customer_sms_status(self, obj):
        return bool(obj.customer_sms_sent_at)

    @admin.action(description="Retry missing email and SMS notifications")
    def retry_missing_notifications(self, request, queryset):
        success_count = 0
        failed_count = 0

        for inquiry in queryset.iterator():
            result = send_inquiry_notifications(inquiry.pk, force=False)
            if result["successful"]:
                success_count += 1
            else:
                failed_count += 1

        if success_count:
            self.message_user(
                request,
                f"Notifications completed for {success_count} enquiries.",
                level=messages.SUCCESS,
            )

        if failed_count:
            self.message_user(
                request,
                (
                    f"{failed_count} enquiries still have notification "
                    "errors. Open them to see details."
                ),
                level=messages.WARNING,
            )

    @admin.action(description="Mark selected enquiries as contacted")
    def mark_as_contacted(self, request, queryset):
        queryset.update(
            status="contacted",
            is_contacted=True,
            last_contacted_at=timezone.now(),
        )

    @admin.action(description="Mark selected enquiries as in progress")
    def mark_as_in_progress(self, request, queryset):
        queryset.update(status="in_progress", is_contacted=True)

    @admin.action(description="Mark selected enquiries as completed")
    def mark_as_completed(self, request, queryset):
        queryset.update(status="completed", is_contacted=True)


@admin.register(InquiryActivity)
class InquiryActivityAdmin(admin.ModelAdmin):
    list_display = (
        "inquiry",
        "activity_type",
        "title",
        "actor",
        "created_at",
    )
    list_filter = ("activity_type", "created_at")
    search_fields = (
        "inquiry__name",
        "inquiry__phone",
        "title",
        "detail",
        "actor__username",
        "actor__email",
    )
    readonly_fields = (
        "inquiry",
        "actor",
        "activity_type",
        "title",
        "detail",
        "created_at",
    )

    def has_add_permission(self, request):
        return False

    def has_change_permission(self, request, obj=None):
        return False
