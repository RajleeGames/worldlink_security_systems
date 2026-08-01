from django.contrib import admin

from .models import StaffProfile


@admin.register(StaffProfile)
class StaffProfileAdmin(admin.ModelAdmin):
    list_display = (
        "display_name",
        "user_email",
        "role",
        "job_title",
        "phone",
        "is_portal_active",
        "last_portal_login",
    )
    list_filter = ("role", "is_portal_active", "created_at")
    list_editable = ("role", "is_portal_active")
    search_fields = (
        "user__username",
        "user__first_name",
        "user__last_name",
        "user__email",
        "job_title",
        "phone",
    )
    readonly_fields = (
        "last_portal_login",
        "created_at",
        "updated_at",
    )
    fieldsets = (
        (
            "Staff account",
            {"fields": ("user", "role", "is_portal_active")},
        ),
        (
            "Staff information",
            {"fields": ("job_title", "phone", "profile_photo")},
        ),
        (
            "Portal activity",
            {
                "fields": (
                    "last_portal_login",
                    "created_at",
                    "updated_at",
                )
            },
        ),
    )

    @admin.display(description="Name", ordering="user__first_name")
    def display_name(self, obj):
        return obj.display_name

    @admin.display(description="Email", ordering="user__email")
    def user_email(self, obj):
        return obj.user.email or "—"
