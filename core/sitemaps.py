from django.contrib.sitemaps import Sitemap
from django.urls import reverse
from catalog.models import CatalogProduct
from insights.models import InsightPost
from products.models import Product
from projects.models import Project
from services.models import Service


def public_queryset(model):
    """Return only records allowed to appear publicly."""
    queryset = model.objects.all()
    field_names = {field.name for field in model._meta.get_fields()}

    if "is_active" in field_names:
        queryset = queryset.filter(is_active=True)
    if "is_published" in field_names:
        queryset = queryset.filter(is_published=True)
    if "published" in field_names:
        queryset = queryset.filter(published=True)

    if "status" in field_names:
        status_field = model._meta.get_field("status")
        choices = {value for value, _label in (status_field.choices or [])}
        if "published" in choices:
            queryset = queryset.filter(status="published")

    return queryset.order_by("pk")


def object_last_modified(obj):
    for field_name in (
        "updated_at",
        "modified_at",
        "published_at",
        "completed_on",
        "created_at",
    ):
        value = getattr(obj, field_name, None)
        if value:
            return value
    return None


class StaticViewSitemap(Sitemap):
    protocol = "https"

    def items(self):
        return [
            "pages:home",
            "pages:about",
            "catalog:shop",
            "services:list",
            "products:list",
            "projects:list",
            "insights:list",
            "enquiries:contact",
            "pages:privacy",
        ]

    def location(self, item):
        return reverse(item)

    def priority(self, item):
        return {
            "pages:home": 1.0,
            "services:list": 0.9,
            "products:list": 0.9,
            "catalog:shop": 0.9,
            "projects:list": 0.8,
            "pages:about": 0.7,
            "insights:list": 0.7,
            "enquiries:contact": 0.7,
            "pages:privacy": 0.3,
        }.get(item, 0.6)

    def changefreq(self, item):
        return {
            "pages:home": "weekly",
            "catalog:shop": "daily",
            "services:list": "weekly",
            "products:list": "weekly",
            "projects:list": "weekly",
            "insights:list": "daily",
            "pages:about": "monthly",
            "enquiries:contact": "monthly",
            "pages:privacy": "yearly",
        }.get(item, "monthly")


class ServiceSitemap(Sitemap):
    protocol = "https"
    changefreq = "monthly"
    priority = 0.8

    def items(self):
        return public_queryset(Service)

    def lastmod(self, obj):
        return object_last_modified(obj)

    def location(self, obj):
        return obj.get_absolute_url()


class ProductSitemap(Sitemap):
    protocol = "https"
    changefreq = "monthly"
    priority = 0.8

    def items(self):
        return public_queryset(Product)

    def lastmod(self, obj):
        return object_last_modified(obj)

    def location(self, obj):
        return obj.get_absolute_url()


class ProjectSitemap(Sitemap):
    protocol = "https"
    changefreq = "monthly"
    priority = 0.7

    def items(self):
        return public_queryset(Project)

    def lastmod(self, obj):
        return object_last_modified(obj)

    def location(self, obj):
        return obj.get_absolute_url()


class InsightSitemap(Sitemap):
    protocol = "https"
    changefreq = "weekly"
    priority = 0.7

    def items(self):
        return public_queryset(InsightPost)

    def lastmod(self, obj):
        return object_last_modified(obj)

    def location(self, obj):
        return obj.get_absolute_url()


class CatalogProductSitemap(Sitemap):
    protocol = "https"
    changefreq = "weekly"
    priority = 0.8

    def items(self):
        return (
            CatalogProduct.objects
            .filter(is_active=True)
            .order_by("pk")
        )

    def lastmod(self, obj):
        return obj.updated_at

    def location(self, obj):
        return obj.get_absolute_url()