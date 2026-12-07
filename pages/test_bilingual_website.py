from django.test import TestCase, override_settings
from django.urls import reverse
from django.utils.translation import override
from django.core.management import call_command
from core.models import WebsiteTranslation
from core.website_language import translate_text, _translations


class BilingualWebsiteTests(TestCase):
    def test_localized_urls_and_header(self):
        en = self.client.get("/about/")
        sw = self.client.get("/sw/about/")
        self.assertEqual(en.status_code, 200)
        self.assertEqual(sw.status_code, 200)
        self.assertContains(en, 'lang="en"')
        self.assertContains(sw, 'lang="sw"')
        self.assertContains(sw, "Kuhusu")
        self.assertContains(en, 'href="/sw/about/"')
        self.assertContains(sw, 'href="/about/"')
        self.assertContains(sw, 'flags/tz.svg')
        self.assertContains(sw, 'flags/gb.svg')
        self.assertContains(sw, 'rel="canonical"')
        with override("sw"):
            self.assertEqual(reverse("catalog:shop"), "/sw/shop/")
        with override("en"):
            self.assertEqual(reverse("catalog:shop"), "/shop/")

    def test_same_page_switch_preserves_query(self):
        r = self.client.get("/shop/?q=camera")
        self.assertContains(r, '/sw/shop/?q=camera')
        r = self.client.get("/sw/shop/?q=camera")
        self.assertContains(r, '/shop/?q=camera')

    def test_unreviewed_sw_not_indexed_and_private_cache(self):
        with override_settings(WORLDLINK_SWAHILI_INDEXABLE=False):
            r = self.client.get("/sw/about/")
            self.assertIn("noindex", r["X-Robots-Tag"])
        for url in ("/sw/warranty/", "/sw/contact/success/", "/sw/shop/basket/"):
            r = self.client.get(url)
            self.assertIn("no-store", r["Cache-Control"])
            self.assertIn("noindex", r["X-Robots-Tag"])

    def test_reviewed_alternates(self):
        with override_settings(WORLDLINK_SWAHILI_INDEXABLE=True):
            r = self.client.get("/about/")
            self.assertContains(r, 'rel="alternate" hreflang="sw"')
            self.assertContains(r, '/sw/about/')
            r = self.client.get("/sw/about/")
            self.assertContains(r, 'rel="alternate" hreflang="en"')

    def test_admin_translation_override_and_escaping(self):
        WebsiteTranslation.objects.create(source="Who we are", swahili="Utambulisho wetu <script>alert(1)</script>")
        r = self.client.get("/sw/about/")
        self.assertContains(r, "Utambulisho wetu &lt;script&gt;")
        self.assertNotContains(r, "<script>alert(1)</script>")
        self.assertNotContains(self.client.get("/about/"), "Utambulisho wetu")

    def test_sync_keeps_admin_edits(self):
        WebsiteTranslation.objects.create(source="Home", swahili="Nyumbani")
        call_command("sync_worldlink_translations")
        self.assertEqual(WebsiteTranslation.objects.get(source="Home").swahili, "Nyumbani")

    def test_contact_labels_and_staff_route(self):
        r = self.client.get("/sw/contact/")
        self.assertEqual(r.status_code, 200)
        self.assertContains(r, "Jina kamili")
        self.assertEqual(self.client.get("/portal/").status_code, 302)
