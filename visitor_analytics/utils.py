import ipaddress
import uuid
from datetime import timedelta
from urllib.parse import urlsplit, urlunsplit

from django.conf import settings
from django.db import transaction
from django.db.models import F
from django.utils import timezone

from .models import PageView, WebsiteVisitor


BOT_MARKERS = (
    "bot",
    "crawler",
    "spider",
    "slurp",
    "bingpreview",
    "facebookexternalhit",
    "telegrambot",
    "discordbot",
    "linkedinbot",
    "twitterbot",
    "headlesschrome",
    "uptimerobot",
)

DEFAULT_EXCLUDED_PREFIXES = (
    "/admin/",
    "/portal/",
    "/static/",
    "/media/",
    "/privacy/consent/",
    "/favicon.ico",
    "/robots.txt",
    "/sitemap",
    "/service-worker.js",
    "/manifest.json",
    "/offline/",
)


def get_client_ip(request):
    """
    WorldLink is behind Cloudflare in production.

    CF-Connecting-IP is therefore preferred so Django receives the
    original client address instead of a Cloudflare edge address.
    REMOTE_ADDR is used for local development and as a fallback.
    """
    candidates = (
        request.META.get("HTTP_CF_CONNECTING_IP", ""),
        request.META.get("REMOTE_ADDR", ""),
    )

    for raw_value in candidates:
        value = (raw_value or "").strip()

        if not value:
            continue

        try:
            return str(ipaddress.ip_address(value))
        except ValueError:
            continue

    return None


def get_country_code(request):
    value = (
        request.META.get("HTTP_CF_IPCOUNTRY", "")
        or ""
    ).strip().upper()

    if len(value) == 2 and value.isalpha():
        return value

    return ""


def clean_path(value):
    value = (value or "/").strip()

    if not value.startswith("/"):
        return "/"

    value = value.split("?", 1)[0].split("#", 1)[0]
    return value[:500] or "/"


def clean_referrer(value):
    value = (value or "").strip()

    if not value:
        return ""

    try:
        parts = urlsplit(value)
        value = urlunsplit(
            (
                parts.scheme,
                parts.netloc,
                parts.path,
                "",
                "",
            )
        )
    except (TypeError, ValueError):
        pass

    return value[:1000]


def is_probable_bot(request):
    user_agent = (
        request.META.get("HTTP_USER_AGENT", "")
        or ""
    ).lower()

    if not user_agent:
        return True

    return any(
        marker in user_agent
        for marker in BOT_MARKERS
    )


def is_prefetch_request(request):
    purpose = (
        request.META.get("HTTP_PURPOSE", "")
        or request.META.get("HTTP_SEC_PURPOSE", "")
        or ""
    ).lower()

    return (
        "prefetch" in purpose
        or "prerender" in purpose
    )


def is_excluded_path(path):
    prefixes = getattr(
        settings,
        "WORLDLINK_ANALYTICS_EXCLUDED_PREFIXES",
        DEFAULT_EXCLUDED_PREFIXES,
    )

    return any(
        path.startswith(prefix)
        for prefix in prefixes
    )


def parse_device(user_agent):
    user_agent = user_agent or ""
    lower = user_agent.lower()

    if "ipad" in lower or "tablet" in lower:
        device_type = WebsiteVisitor.DEVICE_TABLET
    elif (
        "iphone" in lower
        or "ipod" in lower
        or "mobile" in lower
        or (
            "android" in lower
            and "mobile" in lower
        )
    ):
        device_type = WebsiteVisitor.DEVICE_MOBILE
    elif lower:
        device_type = WebsiteVisitor.DEVICE_DESKTOP
    else:
        device_type = WebsiteVisitor.DEVICE_OTHER

    if "edg/" in lower or "edge/" in lower:
        browser = "Microsoft Edge"
    elif "opr/" in lower or "opera" in lower:
        browser = "Opera"
    elif "samsungbrowser/" in lower:
        browser = "Samsung Internet"
    elif "firefox/" in lower or "fxios/" in lower:
        browser = "Firefox"
    elif "crios/" in lower:
        browser = "Chrome iOS"
    elif "chrome/" in lower:
        browser = "Chrome"
    elif "safari/" in lower and "version/" in lower:
        browser = "Safari"
    else:
        browser = "Other"

    if (
        "iphone" in lower
        or "ipad" in lower
        or "ipod" in lower
    ):
        operating_system = "iOS / iPadOS"
    elif "android" in lower:
        operating_system = "Android"
    elif "windows nt" in lower:
        operating_system = "Windows"
    elif "mac os x" in lower or "macintosh" in lower:
        operating_system = "macOS"
    elif "linux" in lower:
        operating_system = "Linux"
    else:
        operating_system = "Other"

    return {
        "device_type": device_type,
        "browser": browser,
        "operating_system": operating_system,
    }


def parse_visitor_id(raw_value):
    if not raw_value:
        return None

    try:
        return uuid.UUID(str(raw_value))
    except (TypeError, ValueError, AttributeError):
        return None


def get_or_create_visitor_id(raw_value=None):
    parsed = parse_visitor_id(raw_value)
    return parsed or uuid.uuid4()


@transaction.atomic
def record_page_view(
    *,
    request,
    visitor_id,
    path=None,
    referrer=None,
    status_code=200,
    prevent_quick_duplicate=True,
):
    path = clean_path(path or request.path)

    if is_excluded_path(path):
        return None, False

    referrer = clean_referrer(
        referrer
        if referrer is not None
        else request.META.get("HTTP_REFERER", "")
    )

    user_agent = (
        request.META.get("HTTP_USER_AGENT", "")
        or ""
    )[:2000]

    device = parse_device(user_agent)

    defaults = {
        "ip_address": get_client_ip(request),
        "country_code": get_country_code(request),
        "user_agent": user_agent,
        "browser": device["browser"],
        "operating_system": device["operating_system"],
        "device_type": device["device_type"],
        "landing_path": path,
        "last_path": path,
        "initial_referrer": referrer,
        "pageview_count": 0,
    }

    visitor, created = WebsiteVisitor.objects.get_or_create(
        visitor_id=visitor_id,
        defaults=defaults,
    )

    if not created:
        visitor.ip_address = defaults["ip_address"]
        visitor.country_code = defaults["country_code"]
        visitor.user_agent = defaults["user_agent"]
        visitor.browser = defaults["browser"]
        visitor.operating_system = defaults["operating_system"]
        visitor.device_type = defaults["device_type"]
        visitor.last_path = path
        visitor.save(
            update_fields=[
                "ip_address",
                "country_code",
                "user_agent",
                "browser",
                "operating_system",
                "device_type",
                "last_path",
                "last_seen",
            ]
        )

    if prevent_quick_duplicate:
        cutoff = timezone.now() - timedelta(seconds=2)

        duplicate_exists = PageView.objects.filter(
            visitor=visitor,
            path=path,
            viewed_at__gte=cutoff,
        ).exists()

        if duplicate_exists:
            return visitor, False

    PageView.objects.create(
        visitor=visitor,
        path=path,
        referrer=referrer,
        status_code=int(status_code or 200),
    )

    WebsiteVisitor.objects.filter(
        pk=visitor.pk
    ).update(
        pageview_count=F("pageview_count") + 1,
        last_path=path,
    )

    visitor.refresh_from_db(
        fields=[
            "pageview_count",
            "last_seen",
            "last_path",
        ]
    )

    return visitor, True
