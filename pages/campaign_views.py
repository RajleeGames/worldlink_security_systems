from django.shortcuts import render
from django.views.decorators.cache import never_cache
from django.views.decorators.http import require_GET
from core.campaign_context import active_campaign
from core.website_language import campaign_value


@never_cache
@require_GET
def offers(request):
    campaign = active_campaign(request)
    packages = []
    products = []
    if campaign:
        packages = list(campaign.packages.filter(is_active=True))
        # Never expose inactive products/categories or pretend unavailable goods are in stock.
        for product in campaign.products.filter(is_active=True, category__is_active=True).select_related("category"):
            saving = None
            if product.price_mode == "fixed" and product.price is not None and product.old_price is not None and product.old_price > product.price:
                saving = product.old_price - product.price
            products.append({"item": product, "saving": saving})
    return render(request, "pages/offers.html", {
        "seasonal_campaign": campaign, "offer_packages": packages, "offer_products": products,
        "page_title": (campaign_value(campaign, "title") + " | WorldLink Offers") if campaign else "Equipment Offers | WorldLink Security Systems",
        "page_description": (campaign_value(campaign, "subtitle") if campaign else "Explore WorldLink equipment, CCTV packages and current offers in Tanzania."),
    })
