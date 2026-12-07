from datetime import timedelta
from decimal import Decimal
from django.test import TestCase, Client
from django.urls import reverse
from django.utils import timezone
from core.models import WarrantyRecord
from catalog.models import CatalogCategory, CatalogProduct
from pages.customer_views import estimate


class CustomerCentreTests(TestCase):
    def test_estimates(self):
        result = estimate(4, Decimal("2"), 24, 30)
        self.assertEqual(result["storage"], Decimal("2.592"))
        self.assertEqual(result["storage_with_margin"], Decimal("3.11040"))
        self.assertEqual(result["bandwidth_with_margin"], Decimal("10.00"))

    def test_pages_and_invalid_calculator(self):
        for name in ("support", "warranty", "cctv_planner", "equipment_compare"):
            self.assertEqual(self.client.get(reverse("pages:" + name)).status_code, 200)
        response = self.client.get(reverse("pages:cctv_planner"), {"cameras": -1, "bitrate": 2, "hours": 24, "days": 30})
        self.assertIsNone(response.context["result"])

    def test_warranty_private_fields_and_status(self):
        today = timezone.localdate()
        record = WarrantyRecord.objects.create(equipment="Example recorder", starts_on=today, ends_on=today+timedelta(days=30), internal_reference="PRIVATE_REFERENCE", internal_notes="PRIVATE_NOTES")
        url = reverse("pages:warranty")
        response = self.client.post(url, {"code": str(record.code)})
        self.assertContains(response, "Example recorder")
        self.assertNotContains(response, "PRIVATE_REFERENCE")
        self.assertNotContains(response, "PRIVATE_NOTES")
        self.assertNotContains(response, str(record.code))
        self.assertIn("no-store", response.headers["Cache-Control"])
        self.assertContains(self.client.post(url, {"code": "00000000-0000-0000-0000-000000000000"}), "Warranty record not found")
        record.revoked = True
        record.save()
        self.assertContains(self.client.post(url, {"code": str(record.code)}), "Not active")
        self.assertEqual(Client(enforce_csrf_checks=True).post(url, {"code": str(record.code)}).status_code, 403)

    def test_compare_excludes_hidden_equipment(self):
        active = CatalogCategory.objects.create(name="Public test category", slug="public-test")
        hidden = CatalogCategory.objects.create(name="Private test category", slug="private-test", is_active=False)
        a = CatalogProduct.objects.create(name="Public test recorder", category=active)
        b = CatalogProduct.objects.create(name="Hidden test recorder", category=active, is_active=False)
        c = CatalogProduct.objects.create(name="Hidden category recorder", category=hidden)
        response = self.client.get(reverse("pages:equipment_compare"), {"item": [a.pk,b.pk,c.pk]})
        self.assertContains(response, "Public test recorder")
        self.assertNotContains(response, "Hidden test recorder")
        self.assertNotContains(response, "Hidden category recorder")

    def test_support_prefills_existing_enquiry(self):
        response = self.client.get(reverse("enquiries:contact"), {"purpose": "support"})
        self.assertIn("Technical support request", response.context["form"].initial["message"])
