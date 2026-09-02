from django.conf import settings
from django.conf.urls.static import static
from django.contrib import admin
from django.contrib.sitemaps.views import sitemap
from django.urls import include, path

from core.seo_views import (
    image_sitemap_xml,
    manifest_json,
    offline_page,
    robots_txt,
    service_worker_js,
    sitemap_index_xml,
)
from core.sitemaps import (
    CatalogProductSitemap,
    InsightSitemap,
    ProductSitemap,
    ProjectSitemap,
    ServiceSitemap,
    StaticViewSitemap,
)


sitemaps = {
    "static": StaticViewSitemap,
    "services": ServiceSitemap,
    "products": ProductSitemap,
    "catalog": CatalogProductSitemap,
    "projects": ProjectSitemap,
    "insights": InsightSitemap,
}


urlpatterns = [
    path(
        "admin/",
        admin.site.urls,
    ),

    # Cookie consent endpoint and staff visitor analytics panel.
    path(
        "",
        include("visitor_analytics.urls"),
    ),

    path(
        "portal/quotations/",
        include("quotations.urls"),
    ),

    path(
        "portal/",
        include("portal.urls"),
    ),

    path(
        "services/",
        include("services.urls"),
    ),

    path(
        "projects/",
        include("projects.urls"),
    ),

    path(
        "software/",
        include("products.urls"),
    ),

    path(
        "insights/",
        include("insights.urls"),
    ),

    path(
        "contact/",
        include("enquiries.urls"),
    ),

    path(
        "sitemap.xml",
        sitemap_index_xml,
        name="sitemap-index",
    ),

    path(
        "sitemap-images.xml",
        image_sitemap_xml,
        name="image-sitemap",
    ),

    path(
        "sitemap-<str:section>.xml",
        sitemap,
        {
            "sitemaps": sitemaps,
        },
        name="sitemap-section",
    ),

    path(
        "robots.txt",
        robots_txt,
        name="robots-txt",
    ),

    path(
        "manifest.json",
        manifest_json,
        name="web-manifest",
    ),

    path(
        "service-worker.js",
        service_worker_js,
        name="service-worker",
    ),

    path(
        "offline/",
        offline_page,
        name="offline-page",
    ),

    path(
        "",
        include("core.urls"),
    ),

    path(
        "",
        include("pages.urls"),
    ),

    path(
        "shop/",
        include("catalog.urls"),
    ),
]


handler404 = "core.seo_views.custom_404"
handler500 = "core.seo_views.custom_500"


if settings.DEBUG:
    urlpatterns += static(
        settings.MEDIA_URL,
        document_root=settings.MEDIA_ROOT,
    )
