
"""Select one scheduled campaign, shared by every public template."""
from django.utils import timezone
from .models import SeasonalCampaign


def active_campaign(request):
    # Reuse the same object across the page view and context processor.
    if not hasattr(request, "_wl_seasonal_campaign"):
        now = timezone.now()
        request._wl_seasonal_campaign = SeasonalCampaign.objects.filter(
            is_active=True, starts_at__lte=now, ends_at__gt=now
        ).first()
    return request._wl_seasonal_campaign


def campaign_context(request):
    if request.path.startswith(("/admin/", "/portal/")):
        return {"seasonal_campaign": None}
    return {"seasonal_campaign": active_campaign(request)}
