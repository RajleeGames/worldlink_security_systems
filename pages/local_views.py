from io import BytesIO

from django.http import Http404, HttpResponse
from django.shortcuts import render
from django.views.decorators.http import require_safe

from core.models import SiteSettings
from core.review_links import valid_review_url
from .brands import BRANDS
from .local_content import LOCAL_SERVICES


def _review_url():
    url = SiteSettings.objects.values_list("google_review_url", flat=True).first() or ""
    return url.strip() if valid_review_url(url) else ""


@require_safe
def local_hub(request):
    return render(request, "pages/local_hub.html", {
        "page_title": "Security & Networking Services in Moshi | WorldLink",
        "page_description": "Explore WorldLink CCTV installation, electric fencing, networking and GPS tracking services from Moshi, Kilimanjaro, Tanzania.",
        "local_services": LOCAL_SERVICES.items(),
    })


@require_safe
def local_service(request, slug):
    service = LOCAL_SERVICES.get(slug)
    if not service:
        raise Http404
    return render(request, "pages/local_service.html", {
        "page_title": service["title"] + " | WorldLink Security Systems",
        "page_description": service["intro"],
        "local_service": service,
        "related_brands": [BRANDS[key] for key in service["brand_slugs"] if key in BRANDS],
    })


@require_safe
def reviews(request):
    url = _review_url()
    if not url:
        raise Http404
    return render(request, "pages/reviews.html", {
        "page_title": "Customer feedback | WorldLink Security Systems",
        "page_description": "Share your honest experience with WorldLink Security Systems on Google.",
        "page_robots": "noindex,follow",
        "review_url": url,
    })


@require_safe
def review_qr(request):
    url = _review_url()
    if not url:
        raise Http404
    import qrcode
    qr = qrcode.QRCode(error_correction=qrcode.constants.ERROR_CORRECT_M, box_size=12, border=4)
    qr.add_data(url)
    qr.make(fit=True)
    output = BytesIO()
    qr.make_image(fill_color="black", back_color="white").save(output, format="PNG")
    response = HttpResponse(output.getvalue(), content_type="image/png")
    response["Content-Disposition"] = 'inline; filename="worldlink-google-review.png"'
    response["Cache-Control"] = "no-store"
    return response
