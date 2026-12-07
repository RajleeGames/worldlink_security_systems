import json

from django.core.exceptions import ValidationError
from django.test import TestCase
from django.urls import reverse

from core.models import SiteSettings
from core.review_links import valid_review_url, validate_review_url, google_maps_link
from core.seo_context import seo_context
from pages.local_content import LOCAL_SERVICES


class LocalVisibilityTests(TestCase):
    def test_guides_and_sitemap(self):
        self.assertContains(self.client.get(reverse("pages:local_hub")), "Security and technology services in Moshi")
        sitemap = self.client.get(reverse("sitemap-section", kwargs={"section": "static"}))
        self.assertContains(sitemap, "/service-coverage/")
        for slug, service in LOCAL_SERVICES.items():
            url = reverse("pages:local_service", args=[slug])
            self.assertContains(self.client.get(url), service["title"])
            self.assertContains(sitemap, url)
        self.assertEqual(self.client.get("/local-services/not-a-service/").status_code, 404)
        self.assertNotContains(sitemap, "/reviews/")

    def test_review_disabled_then_enabled(self):
        site = SiteSettings.objects.create()
        page = reverse("pages:reviews")
        qr = reverse("pages:review_qr")
        self.assertEqual(self.client.get(page).status_code, 404)
        self.assertEqual(self.client.get(qr).status_code, 404)
        site.google_review_url = "https://g.page/r/example/review"
        site.save()
        result = self.client.get(page)
        self.assertContains(result, site.google_review_url)
        self.assertContains(result, "noindex,follow")
        img = self.client.get(qr)
        self.assertEqual(img.status_code, 200)
        self.assertEqual(img["Content-Type"], "image/png")
        self.assertTrue(img.content.startswith(b"\x89PNG\r\n\x1a\n"))
        site.google_review_url = "https://evil.example/review"
        site.save()
        self.assertEqual(self.client.get(page).status_code, 404)

    def test_homepage_google_reviews(self):
        site = SiteSettings.objects.create()
        self.assertNotContains(self.client.get(reverse("pages:home")), 'id="wl-google-feedback-title"')
        site.google_review_url = "https://g.page/r/example/review"
        site.google_maps_url = "https://maps.app.goo.gl/example"
        site.save()
        result = self.client.get(reverse("pages:home"))
        self.assertContains(result, 'id="wl-google-feedback-title"')
        self.assertContains(result, site.google_review_url)
        self.assertContains(result, "Read reviews on Google")
        site.google_review_url = "https://evil.example/review"
        site.save()
        self.assertNotContains(self.client.get(reverse("pages:home")), 'id="wl-google-feedback-title"')

    def test_google_maps_link(self):
        self.assertEqual(google_maps_link("https://maps.app.goo.gl/example"), "https://maps.app.goo.gl/example")
        self.assertEqual(google_maps_link("https://www.google.com/maps/place/example"), "https://www.google.com/maps/place/example")
        self.assertEqual(google_maps_link("https://maps.app.goo.gl.evil.example/example"), "")
        self.assertEqual(google_maps_link("https://google.com/search?q=example"), "")

    def test_review_validation(self):
        for value in ["https://g.page/r/test/review", "https://search.google.com/local/writereview?placeid=example"]:
            self.assertTrue(valid_review_url(value))
        for value in ["http://g.page/r/test/review", "https://g.page.evil.example/review", "https://evil.example/review", "https://g.page@evil.example/review"]:
            with self.assertRaises(ValidationError):
                validate_review_url(value)

    def test_schema_uses_real_data(self):
        from django.test import RequestFactory
        site = SiteSettings.objects.create(street_address="Example street")
        schema = json.loads(seo_context(RequestFactory().get("/"))["organization_schema_json"])
        local = next(n for n in schema["@graph"] if n["@type"] == "LocalBusiness")
        self.assertEqual(local["address"]["streetAddress"], "Example street")
        self.assertNotIn("priceRange", local)
        self.assertNotIn("aggregateRating", local)
