from django.contrib import admin

from .models import (
    Certification,
    FAQ,
    NewsletterSubscriber,
    Partner,
    SiteSettings,
    TeamMember,
    Testimonial,
)


@admin.register(SiteSettings)
class SiteSettingsAdmin(admin.ModelAdmin):
    fieldsets = (
        (
            "Company",
            {
                "fields": (
                    "company_name",
                    "tagline",
                    "short_description",
                )
            },
        ),
        (
            "Contact and location",
            {
                "fields": (
                    "primary_phone",
                    "secondary_phone",
                    "whatsapp_number",
                    "email",
                    "address",
                    "working_hours",
                    "google_maps_embed_url",
                    "google_maps_url",
                )
            },
        ),
        (
            "Branding",
            {
                "fields": (
                    "logo",
                    "favicon",
                    "portal_login_image",
                    "portal_login_image_alt",
                )
            },
        ),
        (
            "Social media",
            {
                "fields": (
                    "facebook_url",
                    "instagram_url",
                    "tiktok_url",
                    "linkedin_url",
                    "youtube_url",
                )
            },
        ),
    )

    def has_add_permission(
        self,
        request,
    ):
        return not SiteSettings.objects.exists()

    def has_delete_permission(
        self,
        request,
        obj=None,
    ):
        return False


@admin.register(Partner)
class PartnerAdmin(admin.ModelAdmin):
    list_display = (
        "name",
        "partner_type",
        "order",
        "is_featured",
        "is_active",
    )

    list_filter = (
        "partner_type",
        "is_featured",
        "is_active",
    )

    list_editable = (
        "order",
        "is_featured",
        "is_active",
    )

    search_fields = (
        "name",
        "short_note",
    )

    ordering = (
        "order",
        "name",
    )


@admin.register(Certification)
class CertificationAdmin(admin.ModelAdmin):
    list_display = (
        "name",
        "issuer",
        "order",
        "is_active",
        "updated_at",
    )

    list_filter = (
        "is_active",
    )

    list_editable = (
        "order",
        "is_active",
    )

    search_fields = (
        "name",
        "issuer",
        "alt_text",
    )

    readonly_fields = (
        "created_at",
        "updated_at",
    )

    ordering = (
        "order",
        "name",
    )

    fieldsets = (
        (
            "Certification",
            {
                "fields": (
                    "name",
                    "issuer",
                    "badge",
                    "alt_text",
                )
            },
        ),
        (
            "Display",
            {
                "fields": (
                    "order",
                    "is_active",
                )
            },
        ),
        (
            "System information",
            {
                "fields": (
                    "created_at",
                    "updated_at",
                )
            },
        ),
    )


@admin.register(TeamMember)
class TeamMemberAdmin(admin.ModelAdmin):
    list_display = (
        "full_name",
        "role",
        "order",
        "is_featured",
        "is_active",
    )

    list_filter = (
        "is_featured",
        "is_active",
    )

    list_editable = (
        "order",
        "is_featured",
        "is_active",
    )

    search_fields = (
        "full_name",
        "role",
        "short_bio",
        "email",
    )

    ordering = (
        "order",
        "full_name",
    )


@admin.register(Testimonial)
class TestimonialAdmin(admin.ModelAdmin):
    list_display = (
        "client_name",
        "company_name",
        "project_type",
        "rating",
        "order",
        "is_featured",
        "is_active",
    )

    list_filter = (
        "rating",
        "project_type",
        "is_featured",
        "is_active",
    )

    list_editable = (
        "rating",
        "order",
        "is_featured",
        "is_active",
    )

    search_fields = (
        "client_name",
        "client_position",
        "company_name",
        "project_type",
        "quote",
    )

    readonly_fields = (
        "created_at",
    )

    ordering = (
        "order",
        "-created_at",
    )


@admin.register(FAQ)
class FAQAdmin(admin.ModelAdmin):
    list_display = (
        "question",
        "category",
        "order",
        "is_featured",
        "is_active",
    )

    list_filter = (
        "category",
        "is_featured",
        "is_active",
    )

    list_editable = (
        "order",
        "is_featured",
        "is_active",
    )

    search_fields = (
        "question",
        "answer",
    )

    ordering = (
        "order",
        "question",
    )


@admin.register(NewsletterSubscriber)
class NewsletterSubscriberAdmin(admin.ModelAdmin):
    list_display = (
        "email",
        "source",
        "is_active",
        "subscribed_at",
    )

    list_filter = (
        "source",
        "is_active",
        "subscribed_at",
    )

    list_editable = (
        "is_active",
    )

    search_fields = (
        "email",
    )

    readonly_fields = (
        "subscribed_at",
        "updated_at",
    )

    ordering = (
        "-subscribed_at",
    )