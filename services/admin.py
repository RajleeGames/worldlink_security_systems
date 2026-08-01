from django.contrib import admin

from .models import Service, ServiceCategory, ServiceImage, ServicePoint


class ServicePointInline(admin.TabularInline):
    model = ServicePoint
    extra = 0
    fields = ("section", "text", "order")
    ordering = ("section", "order")


class ServiceImageInline(admin.TabularInline):
    model = ServiceImage
    extra = 0
    fields = ("image", "title", "alt_text", "order")
    ordering = ("order",)


@admin.register(ServiceCategory)
class ServiceCategoryAdmin(admin.ModelAdmin):
    list_display = ("name", "order", "is_active")
    list_editable = ("order", "is_active")
    search_fields = ("name", "description")
    prepopulated_fields = {"slug": ("name",)}


@admin.register(Service)
class ServiceAdmin(admin.ModelAdmin):
    list_display = ("name", "category", "is_featured", "is_active", "order")
    list_filter = ("category", "is_featured", "is_active")
    list_editable = ("is_featured", "is_active", "order")
    search_fields = ("name", "short_description", "overview", "seo_title")
    prepopulated_fields = {"slug": ("name",)}
    autocomplete_fields = ("category",)
    inlines = (ServicePointInline, ServiceImageInline)
    fieldsets = (
        ("Identity", {
            "fields": ("category", "name", "slug", "icon", "short_description")
        }),
        ("Content", {
            "fields": ("overview", "image", "primary_button_label")
        }),
        ("Search engines", {
            "fields": ("seo_title", "seo_description"),
            "classes": ("collapse",),
        }),
        ("Publishing", {
            "fields": ("is_featured", "is_active", "order")
        }),
    )
