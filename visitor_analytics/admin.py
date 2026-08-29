from django.contrib import admin

from .models import PageView, WebsiteVisitor


@admin.register(WebsiteVisitor)
class WebsiteVisitorAdmin(admin.ModelAdmin):
    list_display = (
        "ip_address",
        "country_code",
        "device_type",
        "browser",
        "operating_system",
        "pageview_count",
        "first_seen",
        "last_seen",
    )
    list_filter = (
        "device_type",
        "browser",
        "country_code",
        "first_seen",
        "last_seen",
    )
    search_fields = (
        "ip_address",
        "country_code",
        "browser",
        "operating_system",
        "landing_path",
        "last_path",
        "initial_referrer",
    )
    readonly_fields = (
        "visitor_id",
        "ip_address",
        "country_code",
        "user_agent",
        "browser",
        "operating_system",
        "device_type",
        "landing_path",
        "last_path",
        "initial_referrer",
        "pageview_count",
        "first_seen",
        "last_seen",
    )
    ordering = ("-last_seen",)


@admin.register(PageView)
class PageViewAdmin(admin.ModelAdmin):
    list_display = (
        "visitor",
        "path",
        "status_code",
        "viewed_at",
    )
    list_filter = (
        "status_code",
        "viewed_at",
    )
    search_fields = (
        "visitor__ip_address",
        "path",
        "referrer",
    )
    readonly_fields = (
        "visitor",
        "path",
        "referrer",
        "status_code",
        "viewed_at",
    )
    ordering = ("-viewed_at",)
