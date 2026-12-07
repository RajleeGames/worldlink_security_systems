from django.contrib import admin

from .models import (
    WarrantyRecord,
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
                    "street_address",
                    "google_review_url",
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
        "brand",
        "expires_on",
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
        "holder",
        "credential_number",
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
                    "brand",
                    "holder",
                    "credential_number",
                    "issued_on",
                    "expires_on",
                    "description",
                    "verification_url",
                    "document_image",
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

@admin.register(WarrantyRecord)
class WarrantyRecordAdmin(admin.ModelAdmin):
    list_display = ("equipment", "starts_on", "ends_on", "revoked", "created_at")
    list_filter = ("revoked", "starts_on", "ends_on")
    search_fields = ("equipment", "internal_reference", "code__exact")
    readonly_fields = ("code", "created_at", "updated_at")
    fieldsets = (("Public warranty information", {"fields": ("equipment", "starts_on", "ends_on", "revoked", "code")}),
                 ("Internal information — never displayed publicly", {"fields": ("internal_reference", "internal_notes", "created_at", "updated_at")}))


from .models import SeasonalCampaign, CampaignPackage


class CampaignPackageInline(admin.TabularInline):
    model = CampaignPackage
    extra = 0
    fields = ("kind", "title", "description", "image", "order", "is_active")


@admin.register(SeasonalCampaign)
class SeasonalCampaignAdmin(admin.ModelAdmin):
    list_display = ("title", "theme", "starts_at", "ends_at", "is_active", "live_status")
    list_filter = ("is_active", "theme", "show_banner", "show_home")
    search_fields = ("title", "subtitle", "title_sw")
    filter_horizontal = ("products",)
    inlines = (CampaignPackageInline,)
    fieldsets = (
        ("Campaign", {"fields": ("title", "eyebrow", "subtitle", "button_label", "theme", "background_image")}),
        ("Kiswahili content (ready for Phase 7)", {"fields": ("title_sw", "eyebrow_sw", "subtitle_sw", "button_label_sw"), "classes": ("collapse",)}),
        ("Schedule and visibility", {"fields": ("starts_at", "ends_at", "is_active", "show_banner", "show_home", "show_countdown", "allow_dismiss")}),
        ("Catalogue products", {"fields": ("products",), "description": "Select products with confirmed live prices. The offers centre does not change the shop price."}),
    )

    @admin.display(description="Live now", boolean=True)
    def live_status(self, obj):
        from django.utils import timezone
        now = timezone.now()
        return bool(obj.is_active and obj.starts_at <= now < obj.ends_at)


from .models import WebsiteTranslation


class TranslationStatusFilter(admin.SimpleListFilter):
    title = "Translation status"
    parameter_name = "translation_status"

    def lookups(self, request, model_admin):
        return (("missing", "Needs Kiswahili"), ("translated", "Translated"))

    def queryset(self, request, queryset):
        if self.value() == "missing":
            return queryset.filter(swahili="")
        if self.value() == "translated":
            return queryset.exclude(swahili="")
        return queryset


@admin.register(WebsiteTranslation)
class WebsiteTranslationAdmin(admin.ModelAdmin):
    list_display = ("source_preview", "swahili_preview", "has_translation", "is_active", "updated_at")
    list_filter = (TranslationStatusFilter, "is_active")
    search_fields = ("source", "swahili")
    readonly_fields = ("source_hash", "updated_at")
    list_per_page = 40
    fields = ("source", "swahili", "is_active", "source_hash", "updated_at")

    @admin.display(description="English")
    def source_preview(self, obj):
        return obj.source[:100]

    @admin.display(description="Kiswahili")
    def swahili_preview(self, obj):
        return obj.swahili[:100] or "Needs translation"

    @admin.display(boolean=True, description="Translated")
    def has_translation(self, obj):
        return bool(obj.swahili.strip())
