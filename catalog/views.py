from django.contrib import messages
from django.db.models import Q
from django.shortcuts import get_object_or_404, redirect, render

from products.models import Product as SoftwareProduct

from .forms import CatalogEnquiryForm
from .models import CatalogCategory, CatalogEnquiry, CatalogProduct, SoftwarePricing
from .services.notifications import notify_catalog_enquiry


def shop(request):
    query = (request.GET.get("q") or "").strip()
    category_slug = (request.GET.get("category") or "").strip()
    section = (request.GET.get("section") or "all").strip()

    categories = CatalogCategory.objects.filter(is_active=True)

    hardware = (
        CatalogProduct.objects
        .filter(is_active=True, category__is_active=True)
        .select_related("category")
    )

    software = (
        SoftwareProduct.objects
        .filter(is_active=True)
        .select_related("category")
    )

    if query:
        hardware = hardware.filter(
            Q(name__icontains=query)
            | Q(brand__icontains=query)
            | Q(sku__icontains=query)
            | Q(model_number__icontains=query)
            | Q(short_description__icontains=query)
            | Q(category__name__icontains=query)
        )
        software = software.filter(
            Q(name__icontains=query)
            | Q(short_description__icontains=query)
            | Q(overview__icontains=query)
            | Q(category__name__icontains=query)
        )

    active_category = None
    if category_slug:
        active_category = categories.filter(slug=category_slug).first()
        if active_category:
            hardware = hardware.filter(category=active_category)

    if section == "hardware":
        software = software.none()
    elif section == "software":
        hardware = hardware.none()

    pricing_map = {
        row.product_id: row
        for row in SoftwarePricing.objects.filter(
            product_id__in=software.values_list("id", flat=True)
        )
    }

    software_cards = [
        {"product": product, "pricing": pricing_map.get(product.id)}
        for product in software
    ]

    context = {
        "categories": categories,
        "hardware_products": hardware,
        "software_cards": software_cards,
        "query": query,
        "active_category": active_category,
        "section": section,
        "featured_hardware": CatalogProduct.objects.filter(
            is_active=True,
            is_featured=True,
            category__is_active=True,
        ).select_related("category")[:6],
        "featured_software": (
            SoftwarePricing.objects
            .filter(
                is_featured_in_shop=True,
                product__is_active=True,
            )
            .select_related("product", "product__category")[:6]
        ),
    }
    return render(request, "catalog/shop.html", context)


def product_detail(request, slug):
    product = get_object_or_404(
        CatalogProduct.objects.select_related("category").prefetch_related("gallery"),
        slug=slug,
        is_active=True,
        category__is_active=True,
    )

    related = (
        CatalogProduct.objects
        .filter(category=product.category, is_active=True)
        .exclude(pk=product.pk)
        .select_related("category")[:4]
    )

    form = CatalogEnquiryForm(request.POST or None)

    if request.method == "POST" and form.is_valid():
        enquiry = form.save(commit=False)
        enquiry.item_type = CatalogEnquiry.ItemType.HARDWARE
        enquiry.hardware_product = product
        enquiry.save()

        # The enquiry is already safely stored before any external service is called.
        # Email/SMS failures are isolated inside the notification service and logged,
        # so a temporary Zoho/Beem problem never loses the customer's enquiry.
        notify_catalog_enquiry(enquiry)

        messages.success(
            request,
            "Thank you. WorldLink received your product enquiry and will contact you shortly.",
        )
        return redirect(product.get_absolute_url())

    return render(
        request,
        "catalog/product_detail.html",
        {
            "product": product,
            "related_products": related,
            "enquiry_form": form,
        },
    )
