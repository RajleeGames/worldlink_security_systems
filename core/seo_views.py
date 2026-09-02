from urllib.parse import urljoin
from xml.sax.saxutils import escape

from django.conf import settings
from django.db.models import ImageField
from django.http import HttpResponse, JsonResponse
from django.shortcuts import render
from django.template.loader import get_template
from django.templatetags.static import static
from django.urls import reverse
from django.views.decorators.http import require_GET

from core.models import SiteSettings
from core.sitemaps import public_queryset
from insights.models import InsightPost
from products.models import Product
from projects.models import Project
from services.models import Service


PUBLIC_IMAGE_MODELS = (
    Service,
    Product,
    Project,
    InsightPost,
)

SITEMAP_SECTIONS = (
    "static",
    "services",
    "products",
    "catalog",
    "projects",
    "insights",
)


def _base_url(request):
    configured = str(
        getattr(settings, "SITE_BASE_URL", "") or ""
    ).strip()

    if configured:
        return configured.rstrip("/")

    return request.build_absolute_uri("/").rstrip("/")


def _absolute_url(request, value):
    value = str(value or "").strip()

    if not value:
        return ""

    if value.startswith(("http://", "https://")):
        return value

    return urljoin(
        f"{_base_url(request)}/",
        value.lstrip("/"),
    )


@require_GET
def robots_txt(request):
    base_url = _base_url(request)

    lines = [
        "User-agent: *",
        "Allow: /",
        "",
        "Disallow: /admin/",
        "Disallow: /portal/",
        "Disallow: /media/private/",
        "",
        f"Sitemap: {base_url}/sitemap.xml",
    ]

    return HttpResponse(
        "\n".join(lines),
        content_type="text/plain; charset=utf-8",
    )


@require_GET
def manifest_json(request):
    manifest = {
        "id": "/",
        "name": "WorldLink Security Systems",
        "short_name": "WorldLink",
        "description": (
            "Security systems, networking and software "
            "solutions from WorldLink Security Systems."
        ),
        "start_url": "/?source=pwa",
        "scope": "/",
        "display": "standalone",
        "orientation": "any",
        "background_color": "#ffffff",
        "theme_color": "#07111f",
        "lang": "en",
        "dir": "ltr",
        "categories": [
            "business",
            "security",
            "productivity",
        ],
        "icons": [
            {
                "src": static("seo/icon-192.png"),
                "sizes": "192x192",
                "type": "image/png",
                "purpose": "any",
            },
            {
                "src": static("seo/icon-512.png"),
                "sizes": "512x512",
                "type": "image/png",
                "purpose": "any",
            },
            {
                "src": static(
                    "seo/icon-maskable-512.png"
                ),
                "sizes": "512x512",
                "type": "image/png",
                "purpose": "maskable",
            },
        ],
    }

    response = JsonResponse(
        manifest
    )
    response["Content-Type"] = (
        "application/manifest+json; charset=utf-8"
    )
    response["Cache-Control"] = (
        "public, max-age=3600"
    )

    return response


@require_GET
def service_worker_js(request):
    response = render(
        request,
        "pwa/service-worker.js",
        {
            "pwa_cache_version": str(
                getattr(
                    settings,
                    "PWA_CACHE_VERSION",
                    "v1",
                )
            ),
        },
        content_type=(
            "application/javascript; charset=utf-8"
        ),
    )

    response["Service-Worker-Allowed"] = "/"
    response["Cache-Control"] = (
        "no-cache, no-store, must-revalidate"
    )

    return response


@require_GET
def offline_page(request):
    return render(
        request,
        "pwa/offline.html",
    )


@require_GET
def sitemap_index_xml(request):
    sitemap_urls = []

    for section in SITEMAP_SECTIONS:
        path = reverse(
            "sitemap-section",
            kwargs={
                "section": section,
            },
        )

        sitemap_urls.append(
            _absolute_url(
                request,
                path,
            )
        )

    sitemap_urls.append(
        _absolute_url(
            request,
            reverse("image-sitemap"),
        )
    )

    body = [
        '<?xml version="1.0" encoding="UTF-8"?>',
        (
            '<sitemapindex '
            'xmlns="http://www.sitemaps.org/'
            'schemas/sitemap/0.9">'
        ),
    ]

    for location in sitemap_urls:
        body.extend(
            [
                "  <sitemap>",
                (
                    "    <loc>"
                    f"{escape(location)}"
                    "</loc>"
                ),
                "  </sitemap>",
            ]
        )

    body.append(
        "</sitemapindex>"
    )

    response = HttpResponse(
        "\n".join(body),
        content_type=(
            "application/xml; charset=utf-8"
        ),
    )
    response["Cache-Control"] = (
        "public, max-age=3600"
    )

    return response


def _object_image_urls(request, obj):
    urls = []

    for field in obj._meta.fields:
        if not isinstance(
            field,
            ImageField,
        ):
            continue

        file_value = getattr(
            obj,
            field.name,
            None,
        )

        if not file_value:
            continue

        try:
            url = file_value.url
        except (
            ValueError,
            AttributeError,
        ):
            continue

        absolute = _absolute_url(
            request,
            url,
        )

        if (
            absolute
            and absolute not in urls
        ):
            urls.append(
                absolute
            )

    return urls


@require_GET
def image_sitemap_xml(request):
    pages = {}

    for model in PUBLIC_IMAGE_MODELS:
        for obj in public_queryset(
            model
        ).iterator():
            try:
                page_url = _absolute_url(
                    request,
                    obj.get_absolute_url(),
                )
            except Exception:
                continue

            image_urls = _object_image_urls(
                request,
                obj,
            )

            if image_urls:
                pages.setdefault(
                    page_url,
                    set(),
                ).update(
                    image_urls
                )

    home_url = _absolute_url(
        request,
        reverse("pages:home"),
    )

    homepage_images = pages.setdefault(
        home_url,
        set(),
    )

    homepage_images.add(
        _absolute_url(
            request,
            static(
                "seo/og-default.png"
            ),
        )
    )

    try:
        site = (
            SiteSettings.objects
            .order_by("pk")
            .first()
        )
    except Exception:
        site = None

    if site:
        homepage_images.update(
            _object_image_urls(
                request,
                site,
            )
        )

    body = [
        '<?xml version="1.0" encoding="UTF-8"?>',
        (
            '<urlset '
            'xmlns="http://www.sitemaps.org/'
            'schemas/sitemap/0.9" '
            'xmlns:image="http://www.google.com/'
            'schemas/sitemap-image/1.1">'
        ),
    ]

    for page_url in sorted(
        pages
    ):
        images = sorted(
            url
            for url in pages[page_url]
            if url
        )

        if not images:
            continue

        body.append(
            "  <url>"
        )
        body.append(
            (
                "    <loc>"
                f"{escape(page_url)}"
                "</loc>"
            )
        )

        for image_url in images:
            body.append(
                "    <image:image>"
            )
            body.append(
                (
                    "      <image:loc>"
                    f"{escape(image_url)}"
                    "</image:loc>"
                )
            )
            body.append(
                "    </image:image>"
            )

        body.append(
            "  </url>"
        )

    body.append(
        "</urlset>"
    )

    response = HttpResponse(
        "\n".join(body),
        content_type=(
            "application/xml; charset=utf-8"
        ),
    )
    response["Cache-Control"] = (
        "public, max-age=3600"
    )

    return response


def _standalone_error_response(
    template_name,
    status,
):
    template = get_template(
        template_name
    )
    html = template.render(
        {}
    )

    return HttpResponse(
        html,
        status=status,
    )


def custom_404(
    request,
    exception,
):
    return _standalone_error_response(
        "errors/404.html",
        404,
    )


def custom_500(request):
    return _standalone_error_response(
        "errors/500.html",
        500,
    )
