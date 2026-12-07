from django.http import Http404, HttpResponse
from django.shortcuts import render
from django.views.decorators.http import require_safe
from core.models import SiteSettings
from core.context_processors import DEFAULT_SITE
from .corporate_data import INDUSTRIES, PROGRAMMES
from .corporate_pdf import build_profile_pdf


def meta(title, description, **context):
    return {"page_title": title + " | WorldLink Security Systems", "page_description": description, **context}


@require_safe
def corporate(request):
    return render(request, "pages/corporate.html", meta("Corporate & institutional solutions", "Security, networking, equipment procurement and maintenance for organisations in Tanzania.", industries=INDUSTRIES.items(), programmes=PROGRAMMES.items()))


@require_safe
def industry(request, slug):
    item = INDUSTRIES.get(slug)
    if item is None:
        raise Http404("Unknown industry")
    return render(request, "pages/corporate_industry.html", meta(item["name"] + " solutions", item["intro"], item=item, slug=slug, industries=INDUSTRIES.items()))


@require_safe
def programme(request, slug):
    item = PROGRAMMES.get(slug)
    if item is None:
        raise Http404("Unknown corporate service")
    return render(request, "pages/corporate_programme.html", meta(item["title"], item["intro"], item=item))


@require_safe
def profile(request):
    return render(request, "pages/company_profile.html", meta("Company profile", "WorldLink Security Systems capability overview and public contact information.", industries=INDUSTRIES.values()))


@require_safe
def profile_pdf(request):
    site = SiteSettings.objects.first() or DEFAULT_SITE
    response = HttpResponse(build_profile_pdf(site), content_type="application/pdf")
    response["Content-Disposition"] = 'attachment; filename="WorldLink-Company-Profile.pdf"'
    response["X-Content-Type-Options"] = "nosniff"
    response["Cache-Control"] = "no-cache"
    return response
