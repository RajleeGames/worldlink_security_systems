from django.test import TestCase
from django.urls import reverse
from core.models import NewsletterSubscriber
from enquiries.forms import InquiryForm
from catalog.models import CatalogCategory, CatalogProduct
from core.sitemaps import CatalogProductSitemap


class LaunchReadinessTests(TestCase):
    def test_external_newsletter_redirect_is_blocked(self):
        response = self.client.post(reverse("core:newsletter_subscribe"), {"email": "test@example.com"}, HTTP_REFERER="https://external.example/")
        self.assertEqual(response.status_code, 302)
        self.assertEqual(response["Location"], "/")
        self.assertTrue(NewsletterSubscriber.objects.filter(email="test@example.com").exists())

    def test_enquiry_message_length(self):
        form = InquiryForm(data={"name": "Test Customer", "phone": "0780850748", "service": "other", "message": "x" * 3001})
        self.assertFalse(form.is_valid())
        self.assertIn("message", form.errors)

    def test_public_pages_and_metadata(self):
        for path in ("/", "/about/", "/certifications/", "/brands/dahua/", "/service-coverage/", "/support/", "/tools/cctv-calculator/", "/corporate/", "/company-profile/"):
            with self.subTest(path=path):
                response = self.client.get(path)
                self.assertEqual(response.status_code, 200)
                self.assertContains(response, 'rel="canonical"')
                self.assertContains(response, 'name="description"')
                self.assertContains(response, "phase5-clean")

    def test_private_response_headers(self):
        for path in ("/portal/", "/warranty/", "/contact/success/", "/shop/basket/"):
            with self.subTest(path=path):
                response = self.client.get(path)
                self.assertIn("no-store", response["Cache-Control"])
                self.assertIn("noindex", response["X-Robots-Tag"])
        self.assertEqual(self.client.get("/portal/").status_code, 302)

    def test_hidden_category_not_in_sitemap(self):
        category = CatalogCategory.objects.create(name="Hidden test", slug="hidden-launch-test", is_active=False)
        product = CatalogProduct.objects.create(name="Hidden product", category=category, short_description="Test")
        self.assertNotIn(product.pk, list(CatalogProductSitemap().items().values_list("pk", flat=True)))
