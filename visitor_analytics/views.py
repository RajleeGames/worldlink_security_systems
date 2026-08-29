import json
from datetime import timedelta

from django.conf import settings
from django.core.paginator import Paginator
from django.db.models import Count, Q
from django.http import JsonResponse
from django.shortcuts import get_object_or_404, render
from django.utils import timezone
from django.views.decorators.csrf import csrf_exempt
from django.views.decorators.http import require_POST

from portal.decorators import roles_required
from portal.models import StaffProfile

from .models import PageView, WebsiteVisitor
from .utils import (
    clean_path,
    clean_referrer,
    get_or_create_visitor_id,
    is_excluded_path,
    parse_visitor_id,
    record_page_view,
)


CONSENT_COOKIE = "wl_cookie_consent"
VISITOR_COOKIE = "wl_visitor_id"


def _cookie_max_age():
    days = getattr(
        settings,
        "WORLDLINK_COOKIE_CONSENT_DAYS",
        180,
    )

    try:
        days = int(days)
    except (TypeError, ValueError):
        days = 180

    return max(days, 1) * 86400


def _cookie_secure():
    return bool(
        getattr(
            settings,
            "SESSION_COOKIE_SECURE",
            False,
        )
    )


@csrf_exempt
@require_POST
def cookie_consent(request):
    content_type = (
        request.headers.get("Content-Type", "")
        or ""
    ).lower()

    if "application/json" not in content_type:
        return JsonResponse(
            {
                "ok": False,
                "error": "JSON request required.",
            },
            status=415,
        )

    try:
        payload = json.loads(
            request.body.decode("utf-8")
            if request.body
            else "{}"
        )
    except (UnicodeDecodeError, ValueError):
        return JsonResponse(
            {
                "ok": False,
                "error": "Invalid JSON body.",
            },
            status=400,
        )

    choice = str(
        payload.get("choice", "")
    ).strip().lower()

    if choice not in {
        "necessary",
        "analytics",
    }:
        return JsonResponse(
            {
                "ok": False,
                "error": "Invalid consent choice.",
            },
            status=400,
        )

    response = JsonResponse(
        {
            "ok": True,
            "choice": choice,
        }
    )

    cookie_options = {
        "max_age": _cookie_max_age(),
        "secure": _cookie_secure(),
        "httponly": False,
        "samesite": "Lax",
    }

    response.set_cookie(
        CONSENT_COOKIE,
        choice,
        **cookie_options,
    )

    if choice == "analytics":
        visitor_id = get_or_create_visitor_id(
            request.COOKIES.get(VISITOR_COOKIE)
        )

        response.set_cookie(
            VISITOR_COOKIE,
            str(visitor_id),
            max_age=_cookie_max_age(),
            secure=_cookie_secure(),
            httponly=True,
            samesite="Lax",
        )

        current_path = clean_path(
            payload.get("path") or "/"
        )

        referrer = clean_referrer(
            payload.get("referrer", "")
        )

        if not is_excluded_path(current_path):
            try:
                record_page_view(
                    request=request,
                    visitor_id=visitor_id,
                    path=current_path,
                    referrer=referrer,
                    status_code=200,
                )
            except Exception:
                # Consent should still be saved if analytics storage
                # is temporarily unavailable.
                pass

    else:
        existing_visitor_id = parse_visitor_id(
            request.COOKIES.get(VISITOR_COOKIE)
        )

        if existing_visitor_id:
            WebsiteVisitor.objects.filter(
                visitor_id=existing_visitor_id
            ).delete()

        response.delete_cookie(
            VISITOR_COOKIE,
            samesite="Lax",
        )

    return response


def _range_start(range_key):
    now = timezone.now()

    if range_key == "today":
        local_now = timezone.localtime(now)
        return local_now.replace(
            hour=0,
            minute=0,
            second=0,
            microsecond=0,
        )

    if range_key == "30d":
        return now - timedelta(days=30)

    if range_key == "all":
        return None

    return now - timedelta(days=7)


@roles_required(
    StaffProfile.ROLE_SUPER_ADMIN,
    StaffProfile.ROLE_CONTENT_MANAGER,
)
def analytics_dashboard(request):
    profile = request.staff_profile

    range_key = (
        request.GET.get("range", "7d")
        or "7d"
    ).strip()

    if range_key not in {
        "today",
        "7d",
        "30d",
        "all",
    }:
        range_key = "7d"

    since = _range_start(range_key)

    visitors = WebsiteVisitor.objects.all()
    range_page_views = PageView.objects.all()

    if since is not None:
        visitors = visitors.filter(
            last_seen__gte=since
        )
        range_page_views = range_page_views.filter(
            viewed_at__gte=since
        )

    query = (
        request.GET.get("q", "")
        or ""
    ).strip()
    device = (
        request.GET.get("device", "")
        or ""
    ).strip()
    country = (
        request.GET.get("country", "")
        or ""
    ).strip().upper()

    if query:
        visitors = visitors.filter(
            Q(ip_address__icontains=query)
            | Q(country_code__icontains=query)
            | Q(browser__icontains=query)
            | Q(operating_system__icontains=query)
            | Q(landing_path__icontains=query)
            | Q(last_path__icontains=query)
            | Q(page_views__path__icontains=query)
        ).distinct()

    if device:
        visitors = visitors.filter(
            device_type=device
        )

    if country:
        visitors = visitors.filter(
            country_code=country[:2]
        )

    filtered_page_views = range_page_views.filter(
        visitor__in=visitors
    )

    now = timezone.now()
    local_today = timezone.localtime(now).date()
    five_minutes_ago = now - timedelta(minutes=5)

    today_page_views = PageView.objects.filter(
        viewed_at__date=local_today
    ).count()

    today_visitors = WebsiteVisitor.objects.filter(
        page_views__viewed_at__date=local_today
    ).distinct().count()

    live_visitors = WebsiteVisitor.objects.filter(
        last_seen__gte=five_minutes_ago
    ).count()

    total_visitors = WebsiteVisitor.objects.count()

    top_pages = list(
        filtered_page_views
        .values("path")
        .annotate(
            views=Count("id"),
            visitors=Count(
                "visitor_id",
                distinct=True,
            ),
        )
        .order_by("-views", "path")[:10]
    )

    top_countries = list(
        visitors.exclude(country_code="")
        .values("country_code")
        .annotate(
            visitors=Count("id")
        )
        .order_by(
            "-visitors",
            "country_code",
        )[:8]
    )

    recent_views = (
        filtered_page_views
        .select_related("visitor")
        .order_by("-viewed_at")[:12]
    )

    daily = []
    raw_counts = []

    for offset in range(6, -1, -1):
        day = local_today - timedelta(days=offset)
        count = PageView.objects.filter(
            viewed_at__date=day
        ).count()
        raw_counts.append(count)
        daily.append(
            {
                "day": day,
                "count": count,
            }
        )

    max_count = max(raw_counts or [1]) or 1

    for item in daily:
        item["height"] = max(
            4,
            round(
                (
                    item["count"]
                    / max_count
                )
                * 100
            ),
        )

    paginator = Paginator(
        visitors.order_by("-last_seen"),
        30,
    )
    page_obj = paginator.get_page(
        request.GET.get("page")
    )

    available_countries = (
        WebsiteVisitor.objects
        .exclude(country_code="")
        .values_list(
            "country_code",
            flat=True,
        )
        .distinct()
        .order_by("country_code")
    )

    context = {
        "profile": profile,
        "active_portal_section": "analytics",
        "range_key": range_key,
        "query": query,
        "device": device,
        "country": country,
        "page_obj": page_obj,
        "today_page_views": today_page_views,
        "today_visitors": today_visitors,
        "live_visitors": live_visitors,
        "total_visitors": total_visitors,
        "top_pages": top_pages,
        "top_countries": top_countries,
        "recent_views": recent_views,
        "daily": daily,
        "available_countries": available_countries,
        "retention_days": getattr(
            settings,
            "WORLDLINK_ANALYTICS_RETENTION_DAYS",
            90,
        ),
    }

    return render(
        request,
        "visitor_analytics/dashboard.html",
        context,
    )


@roles_required(
    StaffProfile.ROLE_SUPER_ADMIN,
    StaffProfile.ROLE_CONTENT_MANAGER,
)
def visitor_detail(request, visitor_id):
    profile = request.staff_profile

    visitor = get_object_or_404(
        WebsiteVisitor,
        visitor_id=visitor_id,
    )

    paginator = Paginator(
        visitor.page_views.order_by("-viewed_at"),
        50,
    )
    page_obj = paginator.get_page(
        request.GET.get("page")
    )

    return render(
        request,
        "visitor_analytics/visitor_detail.html",
        {
            "profile": profile,
            "active_portal_section": "analytics",
            "visitor": visitor,
            "page_obj": page_obj,
        },
    )
