from django.contrib import admin

from .models import Product, ProductCategory, ProductImage, ProductPoint


class ProductPointInline(admin.TabularInline):
    model = ProductPoint
    extra = 0
    fields = ("section", "text", "order")
    ordering = ("section", "order")


class ProductImageInline(admin.TabularInline):
    model = ProductImage
    extra = 0
    fields = ("image", "title", "alt_text", "order")
    ordering = ("order",)


@admin.register(ProductCategory)
class ProductCategoryAdmin(admin.ModelAdmin):
    list_display = ("name", "order", "is_active")
    list_editable = ("order", "is_active")
    search_fields = ("name", "description")
    prepopulated_fields = {"slug": ("name",)}


@admin.register(Product)
class ProductAdmin(admin.ModelAdmin):
    list_display = ("name", "category", "eyebrow", "is_featured", "is_active", "order")
    list_filter = ("category", "is_featured", "is_active")
    list_editable = ("is_featured", "is_active", "order")
    search_fields = ("name", "short_description", "overview", "seo_title")
    prepopulated_fields = {"slug": ("name",)}
    autocomplete_fields = ("category",)
    inlines = (ProductPointInline, ProductImageInline)
    fieldsets = (
        ("Identity", {
            "fields": ("category", "name", "slug", "eyebrow", "short_description")
        }),
        ("Content", {
            "fields": ("overview", "support_information")
        }),
        ("Images", {
            "fields": ("logo", "screenshot", "hero_image")
        }),
        ("Calls to action", {
            "fields": (
                "demo_url",
                "primary_button_label",
                "secondary_button_label",
                "secondary_button_url",
            )
        }),
        ("Search engines", {
            "fields": ("seo_title", "seo_description"),
            "classes": ("collapse",),
        }),
        ("Publishing", {
            "fields": ("is_featured", "is_active", "order")
        }),
    )
