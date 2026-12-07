from urllib.parse import urlsplit

from django.core.exceptions import ValidationError


def valid_review_url(value):
    """Only HTTPS Google review links; no arbitrary external redirects."""
    try:
        value = (value or "").strip()
        parts = urlsplit(value)
        host = parts.hostname or ""
        if (parts.scheme != "https" or parts.username or parts.password or parts.port not in (None, 443)
                or len(value) > 1000 or any(ord(c) < 33 or ord(c) == 127 for c in value)):
            return False
        return ((host == "g.page" and parts.path.endswith("/review"))
                or (host in {"google.com", "www.google.com", "search.google.com"}
                    and parts.path.rstrip("/") == "/local/writereview"
                    and bool(parts.query)))
    except (ValueError, TypeError, AttributeError):
        return False


def google_maps_link(value):
    """Use only a configured HTTPS Google Maps link to read public reviews."""
    try:
        value = (value or "").strip()
        parts = urlsplit(value)
        host = parts.hostname or ""
        if (parts.scheme != "https" or parts.username or parts.password or parts.port not in (None, 443)
                or len(value) > 2000 or any(ord(c) < 33 or ord(c) == 127 for c in value)):
            return ""
        if host in {"maps.app.goo.gl", "maps.google.com"} and parts.path:
            return value
        if host in {"google.com", "www.google.com", "www.google.co.tz"} and (parts.path == "/maps" or parts.path.startswith("/maps/")):
            return value
        if host == "goo.gl" and parts.path.startswith("/maps/"):
            return value
        return ""
    except (ValueError, TypeError, AttributeError):
        return ""


def validate_review_url(value):
    if value and not valid_review_url(value):
        raise ValidationError("Enter the HTTPS Google Business Profile review link (such as g.page/.../review).")
