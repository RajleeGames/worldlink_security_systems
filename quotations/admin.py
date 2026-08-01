from django.contrib import admin

from .models import (
    Quotation,
    QuotationActivity,
    QuotationItem,
    QuotationSettings,
)


class QuotationItemInline(admin.TabularInline):
    model = QuotationItem
    extra = 0
    fields = (
        "position",
        "line_type",
        "title",
        "description",
        "quantity",
        "unit_price",
        "amount",
    )


class QuotationActivityInline(admin.TabularInline):
    model = QuotationActivity
    extra = 0
    can_delete = False
    readonly_fields = (
        "actor",
        "activity_type",
        "title",
        "detail",
        "created_at",
    )


@admin.register(QuotationSettings)
class QuotationSettingsAdmin(admin.ModelAdmin):
    fieldsets = (
        (
            "Company identity",
            {
                "fields": (
                    "company_name",
                    "tagline",
                    "logo",
                    "tin",
                )
            },
        ),
        (
            "Contact details",
            {
                "fields": (
                    "po_box",
                    "city",
                    "primary_phone",
                    "secondary_phone",
                    "other_phone",
                    "email",
                    "address",
                )
            },
        ),
        (
            "Document defaults",
            {
                "fields": (
                    "default_currency",
                    "default_validity_days",
                    "default_payment_note",
                    "default_terms",
                    "approval_statement",
                    "updated_at",
                )
            },
        ),
    )
    readonly_fields = ("updated_at",)

    def has_add_permission(self, request):
        return not QuotationSettings.objects.exists()

    def has_delete_permission(self, request, obj=None):
        return False


@admin.register(Quotation)
class QuotationAdmin(admin.ModelAdmin):
    list_display = (
        "number",
        "customer_display_name",
        "document_type",
        "layout_type",
        "status",
        "issue_date",
        "valid_until",
        "total_display",
    )
    list_filter = (
        "status",
        "document_type",
        "layout_type",
        "issue_date",
    )
    search_fields = (
        "number",
        "customer_name",
        "customer_company",
        "customer_phone",
        "customer_email",
        "project_title",
    )
    readonly_fields = (
        "number",
        "sent_at",
        "accepted_at",
        "created_at",
        "updated_at",
    )
    inlines = [QuotationItemInline, QuotationActivityInline]

    @admin.display(description="Total")
    def total_display(self, obj):
        return f"{obj.currency} {obj.total:,.0f}"


@admin.register(QuotationItem)
class QuotationItemAdmin(admin.ModelAdmin):
    list_display = (
        "quotation",
        "position",
        "line_type",
        "title",
        "quantity",
        "unit_price",
        "amount",
    )
    list_filter = ("line_type",)
    search_fields = ("quotation__number", "title", "description")


@admin.register(QuotationActivity)
class QuotationActivityAdmin(admin.ModelAdmin):
    list_display = (
        "quotation",
        "activity_type",
        "title",
        "actor",
        "created_at",
    )
    list_filter = ("activity_type", "created_at")
    search_fields = ("quotation__number", "title", "detail")
    readonly_fields = (
        "quotation",
        "actor",
        "activity_type",
        "title",
        "detail",
        "created_at",
    )
