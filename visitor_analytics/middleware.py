import logging

from django.conf import settings

from .utils import (
    get_or_create_visitor_id,
    is_excluded_path,
    is_prefetch_request,
    is_probable_bot,
    record_page_view,
)


logger = logging.getLogger(__name__)


class VisitorAnalyticsMiddleware:
    """
    Record consented public HTML page views.

    A visitor is tracked only when the browser explicitly contains:
        wl_cookie_consent=analytics
    """

    def __init__(self, get_response):
        self.get_response = get_response

    def __call__(self, request):
        response = self.get_response(request)

        try:
            self._record(request, response)
        except Exception:
            logger.exception(
                "Visitor analytics failed for %s",
                request.path,
            )

        return response

    def _record(self, request, response):
        if request.method != "GET":
            return

        if getattr(
            settings,
            "WORLDLINK_ANALYTICS_REQUIRE_CONSENT",
            True,
        ):
            if (
                request.COOKIES.get("wl_cookie_consent")
                != "analytics"
            ):
                return

        if is_probable_bot(request):
            return

        if is_prefetch_request(request):
            return

        path = request.path or "/"

        if is_excluded_path(path):
            return

        if response.status_code != 200:
            return

        content_type = response.get(
            "Content-Type",
            "",
        ).lower()

        if "text/html" not in content_type:
            return

        raw_visitor_id = request.COOKIES.get(
            "wl_visitor_id"
        )

        if not raw_visitor_id:
            return

        visitor_id = get_or_create_visitor_id(
            raw_visitor_id
        )

        record_page_view(
            request=request,
            visitor_id=visitor_id,
            path=path,
            status_code=response.status_code,
        )
