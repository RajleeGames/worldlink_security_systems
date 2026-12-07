from datetime import timedelta
from decimal import Decimal
from django.core.exceptions import ValidationError
from django.test import TestCase
from django.utils import timezone
from django.utils.translation import override
from catalog.models import CatalogCategory, CatalogProduct


class ShopStockTests(TestCase):
    def setUp(self):
        self.category = CatalogCategory.objects.create(name="Cameras", slug="cameras")
        self.product = CatalogProduct.objects.create(category=self.category, name="Test camera", slug="test-camera", short_description="Camera", price=Decimal("55000"), old_price=Decimal("65000"))

    def test_unknown_does_not_invent_stock(self):
        self.assertIsNone(self.product.stock_quantity)
        self.assertNotIn("Only", self.product.public_stock_label)
        self.product.stock_quantity = 3
        self.assertEqual(self.product.public_stock_status, "unknown")
        self.product.stock_verified_at = timezone.now() - timedelta(days=8)
        self.assertEqual(self.product.public_stock_status, "unknown")

    def test_fresh_low_stock_bilingual(self):
        self.product.stock_quantity = 3
        self.product.stock_verified_at = timezone.now()
        self.product.save()
        with override("en"):
            self.assertEqual(self.product.public_stock_label, "Only 3 left in stock")
        with override("sw"):
            self.assertEqual(self.product.public_stock_label, "Vimebaki vifaa 3 tu")
        self.assertContains(self.client.get("/shop/"), "Only 3 left in stock")
        self.assertContains(self.client.get("/sw/shop/"), "Vimebaki vifaa 3 tu")

    def test_genuine_savings_and_invalid_old_price(self):
        self.assertEqual(self.product.saving_amount, Decimal("10000"))
        self.assertEqual(self.product.saving_percent, 15)
        self.product.old_price = Decimal("45000")
        self.assertIsNone(self.product.saving_amount)
        with self.assertRaises(ValidationError):
            self.product.full_clean()

    def test_zero_stock_label_and_validation(self):
        self.product.stock_quantity = 0
        self.product.stock_verified_at = timezone.now()
        self.assertEqual(self.product.public_stock_status, "out")
        with self.assertRaises(ValidationError):
            self.product.full_clean()
        self.product.availability = "order"
        self.product.full_clean()
        self.assertEqual(self.product.public_stock_status, "order")

    def test_quotation_does_not_decrement_stock(self):
        self.product.stock_quantity = 3
        self.product.stock_verified_at = timezone.now()
        self.product.save()
        r = self.client.post("/shop/basket/data/", {"action":"add", "product_id":self.product.pk,"quantity":1})
        self.assertEqual(r.status_code, 200)
        self.product.refresh_from_db()
        self.assertEqual(self.product.stock_quantity, 3)
