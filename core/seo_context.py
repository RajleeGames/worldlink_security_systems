import json
from urllib.parse import urljoin

from django.conf import settings
from django.templatetags.static import static
from django.utils.safestring import mark_safe

from core.models import SiteSettings


def _absolute_url(request, value):
    value = str(value or "").strip()
    if not value:
        return ""

    if value.startswith(("http://", "https://")):
        return value

    configured_base = str(
        getattr(settings, "SITE_BASE_URL", "") or ""
    ).strip()

    if configured_base:
        return urljoin(
            f"{configured_base.rstrip('/')}/",
            value.lstrip("/"),
        )

    return request.build_absolute_uri(value)


def _safe_json(value):
    raw = json.dumps(
        value,
        ensure_ascii=False,
        separators=(",", ":"),
    )
    raw = (
        raw.replace("<", "\\u003c")
        .replace(">", "\\u003e")
        .replace("&", "\\u0026")
    )
    return mark_safe(raw)


def _site_settings():
    try:
        return SiteSettings.objects.order_by("pk").first()
    except Exception:
        return None


def seo_context(request):
    site = _site_settings()

    company_name = (
        getattr(site, "company_name", "")
        or "WorldLink Security Systems"
    )
    description = (
        getattr(site, "short_description", "")
        or (
            "Professional security systems, networking and "
            "software solutions in Tanzania."
        )
    )

    configured_base = str(
        getattr(settings, "SITE_BASE_URL", "") or ""
    ).strip()

    if configured_base:
        base_url = configured_base.rstrip("/")
    else:
        base_url = request.build_absolute_uri("/").rstrip("/")

    canonical_url = f"{base_url}{request.path}"

    logo_url = ""
    logo = getattr(site, "logo", None)

    if logo:
        try:
            logo_url = _absolute_url(
                request,
                logo.url,
            )
        except (ValueError, AttributeError):
            logo_url = ""

    if not logo_url:
        logo_url = _absolute_url(
            request,
            static("seo/icon-512.png"),
        )

    default_og_image_url = _absolute_url(
        request,
        static("seo/og-default.png"),
    )

    same_as = []

    for field_name in (
        "facebook_url",
        "instagram_url",
        "linkedin_url",
        "youtube_url",
        "tiktok_url",
    ):
        value = str(
            getattr(site, field_name, "") or ""
        ).strip()

        if value:
            same_as.append(value)

    telephone = (
        getattr(site, "primary_phone", "")
        or getattr(site, "phone", "")
        or ""
    )
    email = getattr(site, "email", "") or ""
    address = (
        getattr(site, "address", "")
        or "Moshi, Kilimanjaro, Tanzania"
    )

    organization = {
        "@type": "Organization",
        "@id": f"{base_url}/#organization",
        "name": company_name,
        "url": f"{base_url}/",
        "logo": logo_url,
        "image": default_og_image_url,
    }

    if telephone:
        organization["telephone"] = telephone

    if email:
        organization["email"] = email

    if same_as:
        organization["sameAs"] = same_as

    local_business = {
        "@type": "LocalBusiness",
        "@id": f"{base_url}/#localbusiness",
        "name": company_name,
        "url": f"{base_url}/",
        "image": default_og_image_url,
        "address": {
            "@type": "PostalAddress",
            "streetAddress": address,
            "addressLocality": "Moshi",
            "addressRegion": "Kilimanjaro",
            "addressCountry": "TZ",
        },
        "areaServed": [
            "Moshi",
            "Kilimanjaro",
            "Tanzania",
        ],
        "priceRange": "$$",
    }

    if telephone:
        local_business["telephone"] = telephone

    if email:
        local_business["email"] = email

    latitude = str(
        getattr(settings, "BUSINESS_LATITUDE", "") or ""
    ).strip()
    longitude = str(
        getattr(settings, "BUSINESS_LONGITUDE", "") or ""
    ).strip()

    if latitude and longitude:
        local_business["geo"] = {
            "@type": "GeoCoordinates",
            "latitude": latitude,
            "longitude": longitude,
        }

    website = {
        "@type": "WebSite",
        "@id": f"{base_url}/#website",
        "url": f"{base_url}/",
        "name": company_name,
        "publisher": {
            "@id": f"{base_url}/#organization",
        },
        "inLanguage": "en",
    }

    schema = {
        "@context": "https://schema.org",
        "@graph": [
            organization,
            local_business,
            website,
        ],
    }

    return {
        "site_base_url": base_url,
        "canonical_url": canonical_url,
        "seo_default_title": str(
            getattr(
                settings,
                "SEO_DEFAULT_TITLE",
                company_name,
            )
        ),
        "seo_default_description": str(
            getattr(
                settings,
                "SEO_DEFAULT_DESCRIPTION",
                description,
            )
        ),
        "default_og_image_url": default_og_image_url,
        "google_site_verification": str(
            getattr(
                settings,
                "GOOGLE_SITE_VERIFICATION",
                "",
            )
            or ""
        ).strip(),
        "ga4_measurement_id": str(
            getattr(
                settings,
                "GOOGLE_ANALYTICS_ID",
                "",
            )
            or ""
        ).strip(),
        "clarity_project_id": str(
            getattr(
                settings,
                "MICROSOFT_CLARITY_ID",
                "",
            )
            or ""
        ).strip(),
        "pwa_enabled": bool(
            getattr(
                settings,
                "PWA_ENABLED",
                True,
            )
        ),
        "organization_schema_json": _safe_json(
            schema
        ),
    }
