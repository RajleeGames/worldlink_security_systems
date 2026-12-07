from django.test import TestCase
from django.urls import reverse
from core.models import Certification
from pages.brands import BRANDS


class AuthorityPagesTests(TestCase):
    def test_public_credentials_and_brand_pages(self):
        Certification.objects.create(name="Example public credential", brand="dahua", badge="certifications/example.png")
        Certification.objects.create(name="Private credential", brand="dahua", badge="certifications/private.png", is_active=False)
        response = self.client.get(reverse("pages:certifications"))
        self.assertContains(response, "Example public credential")
        self.assertNotContains(response, "Private credential")
        for slug, brand in BRANDS.items():
            response = self.client.get(reverse("pages:brand_detail", args=[slug]))
            self.assertContains(response, brand["name"] + " solutions in Tanzania.")
            self.assertNotContains(response, "Private credential")
            if slug == "dahua":
                self.assertContains(response, "Example public credential")
            else:
                self.assertNotContains(response, "Example public credential")
        self.assertEqual(self.client.get(reverse("pages:brand_detail", args=["unknown"])).status_code, 404)

    def test_brand_sitemap(self):
        response = self.client.get(reverse("sitemap-section", kwargs={"section": "static"}))
        self.assertContains(response, "/certifications/")
        self.assertContains(response, "/brands/dahua/")
