"""Keep private and session-specific responses out of shared caches and search."""
from django.utils.cache import add_never_cache_headers


class PrivateResponseMiddleware:
    PRIVATE_PREFIXES = ("/admin/", "/portal/", "/warranty/", "/contact/success/", "/shop/basket/", "/shop/request/received/", "/media/private/")

    def __init__(self, get_response):
        self.get_response = get_response

    def __call__(self, request):
        response = self.get_response(request)
        path = request.path_info
        if path.startswith("/sw/"):
            path = path[3:]
        if any(path == prefix.rstrip("/") or path.startswith(prefix) for prefix in self.PRIVATE_PREFIXES):
            add_never_cache_headers(response)
            response["X-Robots-Tag"] = "noindex, nofollow"
        return response
