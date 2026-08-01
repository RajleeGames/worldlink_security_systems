from django.contrib import admin

from .models import InsightCategory, InsightPost


@admin.register(InsightCategory)
class InsightCategoryAdmin(admin.ModelAdmin):
    list_display = (
        "name",
        "order",
        "is_active",
    )
    list_editable = (
        "order",
        "is_active",
    )
    search_fields = ("name",)
    prepopulated_fields = {
        "slug": ("name",),
    }


@admin.register(InsightPost)
class InsightPostAdmin(admin.ModelAdmin):
    list_display = (
        "title",
        "category",
        "author_name",
        "published_at",
        "is_featured",
        "is_published",
    )
    list_filter = (
        "category",
        "is_featured",
        "is_published",
        "published_at",
    )
    list_editable = (
        "is_featured",
        "is_published",
    )
    search_fields = (
        "title",
        "excerpt",
        "content",
        "author_name",
    )
    prepopulated_fields = {
        "slug": ("title",),
    }
    date_hierarchy = "published_at"

    fieldsets = (
        (
            "Article",
            {
                "fields": (
                    "category",
                    "title",
                    "slug",
                    "excerpt",
                    "content",
                )
            },
        ),
        (
            "Media",
            {
                "fields": (
                    "cover_image",
                    "cover_alt_text",
                )
            },
        ),
        (
            "Publishing",
            {
                "fields": (
                    "author_name",
                    "published_at",
                    "is_featured",
                    "is_published",
                )
            },
        ),
        (
            "Search engine information",
            {
                "fields": (
                    "seo_title",
                    "seo_description",
                ),
                "classes": ("collapse",),
            },
        ),
    )