from decimal import Decimal
from django.db.models import Q
from django.shortcuts import render
from django.views.decorators.cache import never_cache
from django.views.decorators.http import require_http_methods, require_safe
from catalog.models import CatalogProduct
from core.models import WarrantyRecord
from .customer_forms import CCTVPlannerForm, WarrantyLookupForm


def meta(title, description, **context):
    return {"page_title": title + " | WorldLink Security Systems", "page_description": description, **context}


def estimate(cameras, bitrate, hours, days):
    # Decimal TB: one TB = 10^12 bytes. Mbps = 10^6 bits/sec.
    network = Decimal(cameras) * Decimal(bitrate)
    storage = network * Decimal(hours) * 3600 * Decimal(days) / Decimal(8000000)
    return {"storage": storage, "storage_with_margin": storage * Decimal("1.20"),
            "bandwidth": network, "bandwidth_with_margin": network * Decimal("1.25")}


@require_safe
def support(request):
    return render(request, "pages/customer_support.html", meta("Customer support", "WorldLink equipment support, warranty verification and installation planning in Tanzania."))


@never_cache
@require_http_methods(["GET", "HEAD", "POST"])
def warranty(request):
    form = WarrantyLookupForm(request.POST if request.method == "POST" else None)
    result = None
    searched = False
    if request.method == "POST" and form.is_valid():
        searched = True
        record = WarrantyRecord.objects.filter(code=form.cleaned_data["code"]).first()
        if record:
            # Never place the model, code, internal references or notes in template context.
            result = {"equipment": record.equipment, "starts_on": record.starts_on, "ends_on": record.ends_on, "status": record.coverage_status}
        form = WarrantyLookupForm()
    return render(request, "pages/warranty_lookup.html", meta("Warranty verification", "Check a warranty code provided by WorldLink.", form=form, result=result, searched=searched, page_robots="noindex,follow"))


@require_safe
def cctv_planner(request):
    form = CCTVPlannerForm(request.GET if request.GET else None)
    result = estimate(**form.cleaned_data) if form.is_valid() else None
    return render(request, "pages/cctv_planner.html", meta("CCTV storage and bandwidth calculator", "Estimate CCTV recording capacity and camera network bandwidth using camera count, bitrate and retention.", form=form, result=result))


@require_safe
def compare(request):
    # Only equipment in the public catalogue, including active categories.
    public = CatalogProduct.objects.filter(is_active=True, category__is_active=True).select_related("category")
    query = request.GET.get("q", "").strip()[:100]
    raw = request.GET.getlist("item")[:20]
    ids = []
    for value in raw:
        if value.isascii() and value.isdigit() and len(value) <= 9 and int(value) > 0 and int(value) not in ids:
            ids.append(int(value))
    too_many = len(ids) > 3
    selected = {p.pk: p for p in public.filter(pk__in=ids[:3])}
    products = [selected[i] for i in ids[:3] if i in selected]
    matches = public
    if query:
        matches = matches.filter(Q(name__icontains=query) | Q(brand__icontains=query) | Q(model_number__icontains=query) | Q(sku__icontains=query))
    matches = list(matches.exclude(pk__in=selected)[:30])
    return render(request, "pages/equipment_compare.html", meta("Compare equipment", "Compare published WorldLink equipment specifications, prices and availability.", query=query, products=products, matches=matches, too_many=too_many, page_robots="noindex,follow" if request.GET else "index,follow"))
