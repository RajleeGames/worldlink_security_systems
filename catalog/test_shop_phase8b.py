from datetime import timedelta
from decimal import Decimal
from django.core.exceptions import ValidationError
from django.test import TestCase
from django.utils import timezone
from catalog.models import CatalogCategory, CatalogProduct, CatalogProductReview


class AdvancedShopTests(TestCase):
    def setUp(self):
        self.product = CatalogProduct.objects.create(category=CatalogCategory.objects.create(name="8B cameras"), name="8B camera", short_description="Camera", price=Decimal("55000"), old_price=Decimal("65000"))

    def test_preserves_stock_freshness(self):
        self.product.stock_quantity = 3
        self.product.stock_verified_at = timezone.now() - timedelta(days=8)
        self.assertEqual(self.product.public_stock_status, "unknown")
        self.assertEqual(self.product.saving_percent, 15)

    def test_flash_expiry(self):
        now = timezone.now()
        self.product.flash_starts_at = now - timedelta(hours=1)
        self.product.flash_ends_at = now + timedelta(hours=1)
        self.assertTrue(self.product.active_flash_deal)
        self.product.flash_ends_at = now - timedelta(minutes=1)
        self.assertFalse(self.product.active_flash_deal)

    def test_badges_require_evidence(self):
        self.product.best_seller = True
        self.assertFalse(self.product.public_best_seller)
        with self.assertRaises(ValidationError):
            self.product.full_clean()
        self.product.best_seller_evidence = "Internal sales report"
        self.assertTrue(self.product.public_best_seller)

    def test_review_privacy_and_publication(self):
        CatalogProductReview.objects.create(product=self.product, customer_name="Hidden Reviewer", rating=4, review_text="Hidden feedback")
        CatalogProductReview.objects.create(product=self.product, customer_name="Public Reviewer", rating=4, review_text="Public feedback", purchase_reference="PRIVATE-INVOICE-8B", verified_purchase=True, is_published=True)
        for prefix in ("", "/sw"):
            response = self.client.get(prefix + self.product.get_absolute_url())
            self.assertContains(response, "Public feedback")
            self.assertNotContains(response, "Hidden feedback")
            self.assertNotContains(response, "PRIVATE-INVOICE-8B")
        review = CatalogProductReview(product=self.product, customer_name="Test", rating=6, review_text="Test", verified_purchase=True)
        with self.assertRaises(ValidationError):
            review.full_clean()

    def test_shop_pages(self):
        for url in ("/shop/", "/sw/shop/"):
            self.assertContains(self.client.get(url), "8B camera")
