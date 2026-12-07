from django.contrib import admin

from .models import (
    CatalogCategory,
    CatalogEnquiry,
    CatalogProduct,
    CatalogProductImage,
    CatalogProductReview,
    SoftwarePricing,
)


class CatalogProductImageInline(admin.TabularInline):
    model = CatalogProductImage
    extra = 1
    fields = ("image", "alt_text", "order")


@admin.register(CatalogCategory)
class CatalogCategoryAdmin(admin.ModelAdmin):
    list_display = ("name", "order", "is_active")
    list_editable = ("order", "is_active")
    prepopulated_fields = {"slug": ("name",)}
    search_fields = ("name", "description")


@admin.register(CatalogProduct)
class CatalogProductAdmin(admin.ModelAdmin):
    list_display = (
        "name",
        "category",
        "brand",
        "price_mode",
        "price",
        "availability",
        "stock_quantity",
        "stock_verified_at",
        "is_featured",
        "is_active",
    )
    list_filter = (
        "category",
        "price_mode",
        "availability",
        "is_featured",
        "is_new",
        "is_active",
    )
    list_editable = ("is_featured", "is_active")
    search_fields = ("name", "brand", "sku", "model_number", "short_description")
    prepopulated_fields = {"slug": ("name",)}
    inlines = (CatalogProductImageInline,)
    readonly_fields = ("stock_verified_at",)
    actions = ("confirm_stock_counts",)

    def save_model(self, request, obj, form, change):
        from django.utils import timezone
        if obj.stock_quantity is None:
            obj.stock_verified_at = None
        elif not change or "stock_quantity" in form.changed_data:
            obj.stock_verified_at = timezone.now()
        super().save_model(request, obj, form, change)

    @admin.action(description="Confirm selected products' counted quantities are still correct")
    def confirm_stock_counts(self, request, queryset):
        from django.utils import timezone
        from django.db.models import Q
        valid = queryset.filter(Q(stock_quantity=0, availability__in=("out", "order")) | Q(stock_quantity__gt=0, availability__in=("in_stock", "limited")))
        count = valid.update(stock_verified_at=timezone.now())
        self.message_user(request, f"Confirmed {count} stock counts. Untracked or inconsistent counts were not changed.")


    fieldsets = (
        ("Product", {
            "fields": (
                "category", "name", "slug", "brand", "sku", "model_number",
                "short_description", "description",
            )
        }),
        ("Features & specifications", {
            "fields": ("key_features", "specifications")
        }),
        ("Commercial", {
            "fields": ("price_mode", "price", "old_price", "availability", "stock_quantity", "stock_verified_at")
        }),
        ("Shop merchandising", {
            "fields": ("flash_starts_at", "flash_ends_at", "best_seller", "best_seller_evidence", "suggested_package"),
        }),
        ("Images", {
            "fields": ("primary_image", "alt_text")
        }),
        ("Publishing", {
            "fields": ("is_featured", "is_new", "is_active", "order")
        }),
        ("SEO", {
            "classes": ("collapse",),
            "fields": ("seo_title", "seo_description"),
        }),
    )


@admin.register(SoftwarePricing)
class SoftwarePricingAdmin(admin.ModelAdmin):
    list_display = (
        "product",
        "minimum_price",
        "maximum_price",
        "show_price",
        "is_featured_in_shop",
        "order",
    )
    list_editable = ("show_price", "is_featured_in_shop", "order")
    search_fields = ("product__name", "price_note", "billing_note")


@admin.register(CatalogEnquiry)
class CatalogEnquiryAdmin(admin.ModelAdmin):
    list_display = (
        "reference",
        "item_name",
        "name",
        "phone",
        "quantity",
        "is_read",
        "created_at",
    )
    list_filter = ("item_type", "is_read", "created_at")
    list_editable = ("is_read",)
    search_fields = (
        "name",
        "phone",
        "email",
        "company",
        "hardware_product__name",
        "hardware_product__sku",
        "hardware_product__model_number",
        "software_product__name",
    )
    readonly_fields = (
        "reference",
        "item_name",
        "created_at",
    )
    fieldsets = (
        ("Enquiry", {
            "fields": (
                "reference",
                "item_type",
                "hardware_product",
                "software_product",
                "item_name",
                "quantity",
                "message",
                "is_read",
                "created_at",
            )
        }),
        ("Customer", {
            "fields": (
                "name",
                "phone",
                "email",
                "company",
            )
        }),
    )


@admin.register(CatalogProductReview)
class CatalogProductReviewAdmin(admin.ModelAdmin):
    list_display = ("product", "customer_name", "rating", "verified_purchase", "is_published", "created_at")
    list_filter = ("verified_purchase", "is_published", "rating")
    search_fields = ("product__name", "customer_name", "purchase_reference")
    autocomplete_fields = ("product",)
