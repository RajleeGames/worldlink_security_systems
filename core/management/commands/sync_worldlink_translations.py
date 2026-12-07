"""Collect missing public texts without changing existing translations."""
from hashlib import sha256
from django.apps import apps
from django.core.management.base import BaseCommand
from django.utils import timezone
from core.language_phrases import PHRASES, TEMPLATE_SOURCES
from core.models import WebsiteTranslation
from core.website_language import normalize

# Explicit public content fields. No private inquiries, warranty records, staff or customer identities.
PUBLIC_FIELDS = {
    "core.SiteSettings": ("tagline", "short_description", "working_hours"),
    "core.Certification": ("name", "issuer", "description"),
    "core.Partner": ("short_note",),
    "core.TeamMember": ("role", "short_bio"),
    "core.Testimonial": ("quote", "project_type", "client_position"),
    "core.FAQ": ("question", "answer"),
    "core.SeasonalCampaign": ("title", "eyebrow", "subtitle", "button_label"),
    "core.CampaignPackage": ("title", "description"),
    "services.Service": ("name", "short_description", "overview", "primary_button_label", "seo_title", "seo_description"),
    "services.ServiceCategory": ("name", "description"),
    "services.ServicePoint": ("text",),
    "products.Product": ("name", "short_description", "overview", "description", "seo_title", "seo_description", "eyebrow"),
    "products.ProductCategory": ("name", "description"),
    "projects.Project": ("title", "name", "short_description", "overview", "description", "challenge", "solution", "result", "seo_title", "seo_description"),
    "insights.InsightPost": ("title", "excerpt", "summary", "seo_title", "seo_description"),
    "insights.InsightCategory": ("name", "description"),
    "catalog.CatalogCategory": ("name", "description"),
    "catalog.CatalogProduct": ("name", "short_description", "description", "key_features", "specifications", "seo_title", "seo_description"),
}


class Command(BaseCommand):
    help = "Sync public texts into the admin translation register; never overwrite existing translations."

    def handle(self, *args, **options):
        sources = set(TEMPLATE_SOURCES) | set(PHRASES)
        for label, names in PUBLIC_FIELDS.items():
            try:
                model = apps.get_model(label)
            except LookupError:
                continue
            fields = {field.name for field in model._meta.get_fields()}
            names = tuple(name for name in names if name in fields)
            if not names:
                continue
            qs = model.objects.all()
            if "is_active" in fields:
                qs = qs.filter(is_active=True)
            if "is_published" in fields:
                qs = qs.filter(is_published=True)
            if "published_at" in fields:
                qs = qs.filter(published_at__lte=timezone.now())
            if label == "services.ServicePoint":
                qs = qs.filter(service__is_active=True)
            if label == "catalog.CatalogProduct":
                qs = qs.filter(category__is_active=True)
            if label == "core.CampaignPackage":
                qs = qs.filter(campaign__is_active=True)
            for row in qs.values_list(*names).iterator(chunk_size=500):
                for value in row:
                    if isinstance(value, str) and value.strip():
                        sources.add(normalize(value))
                        # Catalogue lists are rendered one line at a time in several views.
                        if "\n" in value:
                            sources.update(normalize(line) for line in value.splitlines() if line.strip())
        # Static Python content used by the brand, local-service and corporate pages.
        from pages.brands import BRANDS
        from pages.local_content import LOCAL_SERVICES
        from pages.corporate_data import INDUSTRIES, PROGRAMMES
        def walk(value):
            if isinstance(value, dict):
                for key, item in value.items():
                    if key not in {"slug", "icon", "kind", "purpose", "url", "href", "id", "image", "image_url"}:
                        yield from walk(item)
            elif isinstance(value, (tuple, list)):
                for item in value:
                    yield from walk(item)
            elif isinstance(value, str) and len(value.strip()) > 2 and not value.startswith(("http://", "https://", "/")):
                yield normalize(value)
        for data in (BRANDS, LOCAL_SERVICES, INDUSTRIES, PROGRAMMES):
            sources.update(walk(data))
        existing = set(WebsiteTranslation.objects.values_list("source_hash", flat=True))
        pending = []
        for source in sorted(sources):
            if not source or len(source) > 16000:
                continue
            digest = sha256(source.encode("utf-8")).hexdigest()
            if digest not in existing:
                pending.append(WebsiteTranslation(source=source, source_hash=digest, swahili=PHRASES.get(source, "")))
        WebsiteTranslation.objects.bulk_create(pending, batch_size=250, ignore_conflicts=True)
        count = WebsiteTranslation.objects.count()
        missing = WebsiteTranslation.objects.filter(swahili="", is_active=True).count()
        self.stdout.write(self.style.SUCCESS(f"Translation register: {count} texts; {missing} still need Kiswahili review. Existing translations preserved."))
