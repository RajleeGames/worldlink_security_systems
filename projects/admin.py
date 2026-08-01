from django.contrib import admin
from .models import Project


@admin.register(Project)
class ProjectAdmin(admin.ModelAdmin):
    list_display = ("title", "category", "location", "is_featured", "is_active")
    list_filter = ("category", "is_featured", "is_active")
    list_editable = ("is_featured", "is_active")
    search_fields = ("title", "category", "location", "summary")
    prepopulated_fields = {"slug": ("title",)}
