from django.shortcuts import get_object_or_404, render

from .models import Service


def service_list(request):
    services = Service.objects.filter(is_active=True).select_related("category")
    return render(request, "services/service_list.html", {"services": services, "page_title": "Security & Technology Services in Tanzania | WorldLink", "page_description": "Explore WorldLink security systems, networking, GPS tracking and software services in Moshi, Tanzania."})


def service_detail(request, slug):
    service = get_object_or_404(
        Service.objects.select_related("category").prefetch_related("points", "images"),
        slug=slug,
        is_active=True,
    )
    related = (
        Service.objects.filter(is_active=True)
        .select_related("category")
        .exclude(pk=service.pk)
    )
    if service.category_id:
        related = related.filter(category_id=service.category_id)
    related = related[:3]

    return render(
        request,
        "services/service_detail.html",
        {"service": service, "related_services": related, "page_title": f"{service.seo_title or service.name} | WorldLink", "page_description": service.seo_description or service.short_description},
    )
