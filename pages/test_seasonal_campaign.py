from datetime import timedelta
from decimal import Decimal
from django.test import TestCase
from django.urls import reverse
from django.utils import timezone
from django.core.exceptions import ValidationError
from core.models import SeasonalCampaign, CampaignPackage
from catalog.models import CatalogCategory, CatalogProduct


class SeasonalCampaignTests(TestCase):
    def campaign(self, **kwargs):
        now = timezone.now()
        values = dict(title="Winter Campaign Test", starts_at=now-timedelta(hours=1), ends_at=now+timedelta(days=2), is_active=True)
        values.update(kwargs)
        return SeasonalCampaign.objects.create(**values)

    def test_schedule_and_banner(self):
        self.assertNotContains(self.client.get("/"), 'data-wl-season-banner=')
        self.campaign(title="Expired campaign", starts_at=timezone.now()-timedelta(days=2), ends_at=timezone.now()-timedelta(days=1))
        self.campaign(title="Future campaign", starts_at=timezone.now()+timedelta(days=1), ends_at=timezone.now()+timedelta(days=2))
        self.campaign(title="Inactive campaign", is_active=False)
        live = self.campaign()
        self.assertContains(self.client.get("/"), live.title)
        response = self.client.get(reverse("pages:offers"))
        self.assertContains(response, live.title)
        self.assertNotContains(response, "Expired campaign")
        self.assertNotContains(response, "Future campaign")
        self.assertNotContains(response, "Inactive campaign")
        self.assertIn("no-store", response["Cache-Control"])
        live.show_banner = False
        live.show_home = False
        live.save()
        self.assertNotContains(self.client.get("/"), 'data-wl-season-banner=')

    def test_product_prices_and_visibility(self):
        c = self.campaign()
        category = CatalogCategory.objects.create(name="Test equipment", slug="phase6-test")
        hidden_category = CatalogCategory.objects.create(name="Private category", slug="phase6-hidden", is_active=False)
        def product(name, **kw):
            vals = dict(name=name, category=category, short_description="Test", price=Decimal("55000"), old_price=Decimal("65000"))
            vals.update(kw)
            return CatalogProduct.objects.create(**vals)
        sale = product("Real deal")
        wrong = product("No discount", old_price=Decimal("50000"))
        hidden = product("Hidden equipment", is_active=False)
        inactive_category = product("Hidden category equipment", category=hidden_category)
        c.products.add(sale, wrong, hidden, inactive_category)
        r = self.client.get(reverse("pages:offers"))
        self.assertContains(r, "Save TZS 10,000", count=1)
        self.assertContains(r, "No discount")
        self.assertNotContains(r, "Hidden equipment")
        self.assertNotContains(r, "Hidden category equipment")

    def test_package_builder_link(self):
        c = self.campaign()
        CampaignPackage.objects.create(campaign=c, kind="cctv8", title="Eight camera package")
        r = self.client.get(reverse("pages:offers"))
        self.assertContains(r, "Eight camera package")
        self.assertContains(r, reverse("catalog:package_detail", kwargs={"kind":"cctv"})+"?camera_count=8")

    def test_invalid_dates_and_sitemap(self):
        now = timezone.now()
        c = SeasonalCampaign(title="Invalid", starts_at=now, ends_at=now-timedelta(days=1))
        with self.assertRaises(ValidationError):
            c.full_clean()
        self.assertContains(self.client.get(reverse("sitemap-section", kwargs={"section":"static"})), "/offers/")

    def test_empty_offer_page(self):
        self.assertContains(self.client.get(reverse("pages:offers")), "There is no active seasonal campaign")
