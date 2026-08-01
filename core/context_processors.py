from django.db import OperationalError, ProgrammingError
from .models import SiteSettings


DEFAULT_SITE = {
    "company_name": "WorldLink Security Systems",
    "tagline": "Linking security to every corner",
    "short_description": (
        "Integrated security, networking and software solutions for homes, "
        "businesses and institutions."
    ),
    "primary_phone": "0780 850 748",
    "secondary_phone": "0754 209 615",
    "whatsapp_number": "255780850748",
    "email": "info@worldlinksecurity.co.tz",
    "address": "Moshi, Kilimanjaro, Tanzania",
    "working_hours": "Monday–Saturday, 08:00–18:00",
}


def site_context(request):
    try:
        site = SiteSettings.objects.first()
    except (OperationalError, ProgrammingError):
        site = None

    return {"site_settings": site or DEFAULT_SITE}
