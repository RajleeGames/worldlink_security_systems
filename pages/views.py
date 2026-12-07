from django.http import Http404
from django.shortcuts import render
from catalog.models import CatalogProduct
from .brands import BRANDS, brand_certifications
from django.utils import timezone

from core.models import (
    Certification,
    FAQ,
    Partner,
    TeamMember,
    Testimonial,
)
from insights.models import InsightPost
from products.models import Product
from projects.models import Project
from services.models import Service


FALLBACK_SERVICES = [
    {
        "name": "CCTV & surveillance",
        "slug": "cctv-surveillance",
        "short_description": (
            "Clear monitoring, remote access and dependable "
            "recording for homes and organisations."
        ),
        "icon": "camera",
    },
    {
        "name": "Networking infrastructure",
        "slug": "networking-infrastructure",
        "short_description": (
            "Structured cabling, fibre, Wi-Fi and reliable "
            "connectivity designed for real operations."
        ),
        "icon": "network",
    },
    {
        "name": "Access control",
        "slug": "access-control",
        "short_description": (
            "Biometric attendance, smart doors and controlled "
            "entry for safer workplaces."
        ),
        "icon": "access",
    },
    {
        "name": "Software development",
        "slug": "software-development",
        "short_description": (
            "Business systems, websites and applications built "
            "around your actual workflow."
        ),
        "icon": "code",
    },
    {
        "name": "Electric fence & alarms",
        "slug": "electric-fence-alarms",
        "short_description": (
            "Layered perimeter protection with professional "
            "installation and ongoing support."
        ),
        "icon": "shield",
    },
    {
        "name": "GPS tracking & automation",
        "slug": "gps-tracking-automation",
        "short_description": (
            "Track vehicles, automate gates and improve visibility "
            "across daily operations."
        ),
        "icon": "location",
    },
]


FALLBACK_PRODUCTS = [
    {
        "name": "RetailLink ERP",
        "slug": "retaillink-erp",
        "eyebrow": "Retail and wholesale",
        "short_description": (
            "A modern POS and ERP platform for sales, stock, "
            "branches, debts and reporting."
        ),
    },
    {
        "name": "SchoolLink Academy",
        "slug": "schoollink-academy",
        "eyebrow": "Education management",
        "short_description": (
            "A connected platform for students, fees, academics, "
            "communication and administration."
        ),
    },
    {
        "name": "RestaurantLink",
        "slug": "restaurantlink",
        "eyebrow": "Hospitality operations",
        "short_description": (
            "Orders, kitchen workflow, tables, stock and business "
            "reports in one clear system."
        ),
    },
]


def featured_or_active(
    queryset,
    limit,
):
    featured_items = list(
        queryset.filter(
            is_featured=True,
        )[:limit]
    )

    if featured_items:
        return featured_items

    return list(
        queryset[:limit]
    )


def home(request):
    services = list(
        Service.objects
        .filter(
            is_active=True,
            is_featured=True,
        )
        .select_related(
            "category",
        )[:6]
    )

    products = list(
        Product.objects
        .filter(
            is_active=True,
            is_featured=True,
        )
        .select_related(
            "category",
        )[:3]
    )

    projects = list(
        Project.objects
        .filter(
            is_active=True,
            is_featured=True,
        )[:3]
    )

    # Technology ecosystem.
    # Increased so the moving logo rail
    # has enough logos to look natural.
    partners = featured_or_active(
        Partner.objects.filter(
            is_active=True,
        ),
        12,
    )

    # Certifications.
    # All active certification badges can
    # appear in the moving certification rail.
    certifications = list(
        Certification.objects
        .filter(
            is_active=True,
        )
        .order_by(
            "order",
            "name",
        )[:20]
    )

    # Increased for the testimonial slider.
    testimonials = featured_or_active(
        Testimonial.objects.filter(
            is_active=True,
        ),
        10,
    )

    # Increased for the team slider.
    team_members = featured_or_active(
        TeamMember.objects.filter(
            is_active=True,
        ),
        10,
    )

    faqs = featured_or_active(
        FAQ.objects.filter(
            is_active=True,
        ),
        7,
    )

    published_insights = (
        InsightPost.objects
        .filter(
            is_published=True,
            published_at__lte=timezone.now(),
        )
        .select_related(
            "category",
        )
    )

    insights = featured_or_active(
        published_insights,
        3,
    )

    context = {
        "page_title": "WorldLink Security Systems | CCTV, Networking & Software in Moshi, Tanzania",
        "page_description": "WorldLink Security Systems in Moshi provides CCTV installation, GPS tracking, networking, access control, electric fencing and business software in Tanzania.",
        "services": (
            services
            or FALLBACK_SERVICES
        ),
        "products": (
            products
            or FALLBACK_PRODUCTS
        ),
        "projects": projects,
        "partners": partners,
        "certifications": certifications,
        "testimonials": testimonials,
        "team_members": team_members,
        "faqs": faqs,
        "insights": insights,
    }

    return render(
        request,
        "pages/home.html",
        context,
    )


def about(request):
    team_members = (
        TeamMember.objects
        .filter(
            is_active=True,
        )
        .order_by(
            "order",
            "full_name",
        )
    )

    partners = (
        Partner.objects
        .filter(
            is_active=True,
        )
        .order_by(
            "order",
            "name",
        )[:12]
    )

    return render(
        request,
        "pages/about.html",
        {
            "team_members": team_members,
            "partners": partners,
            "certifications": Certification.objects.filter(is_active=True),
            "page_title": "About WorldLink Security Systems | Moshi, Tanzania",
            "page_description": "Learn about WorldLink security, networking, GPS and software services in Tanzania.",
        },
    )


def privacy(request):
    return render(
        request,
        "pages/privacy.html",
    )


def error_404(
    request,
    exception,
):
    return render(
        request,
        "404.html",
        status=404,
    )


def error_500(request):
    return render(
        request,
        "500.html",
        status=500,
    )

def certifications(request):
    return render(request, "pages/certifications.html", {
        "page_title": "Certifications & Technology Brands | WorldLink Security Systems",
        "page_description": "Explore WorldLink's published technical credentials and technology brands in Tanzania.",
        "brands": BRANDS.values(),
        "certifications": Certification.objects.filter(is_active=True),
        "today": timezone.localdate(),
    })


def brand_detail(request, slug):
    brand = BRANDS.get(slug)
    if brand is None:
        raise Http404("Unknown technology brand")
    return render(request, "pages/brand_detail.html", {
        "brand": brand,
        "page_title": f'{brand["name"]} Solutions in Tanzania | WorldLink Security Systems',
        "page_description": f'{brand["name"]} solutions in Moshi, Tanzania. {brand["description"]}',
        "certifications": brand_certifications(Certification.objects.filter(is_active=True), brand),
        "brand_products": CatalogProduct.objects.filter(is_active=True, brand__icontains=brand["name"])[:12],
        "today": timezone.localdate(),
    })
