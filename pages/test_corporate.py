from django.test import TestCase
from django.urls import reverse
from core.models import SiteSettings
from pages.corporate_data import INDUSTRIES, PROGRAMMES


class CorporateTests(TestCase):
    def test_pages(self):
        for name in ("corporate", "company_profile"):
            self.assertEqual(self.client.get(reverse("pages:"+name)).status_code, 200)
        for slug,item in INDUSTRIES.items():
            response = self.client.get(reverse("pages:corporate_industry", args=[slug]))
            self.assertContains(response, item["name"].replace("&", "&amp;"))
        for slug,item in PROGRAMMES.items():
            response = self.client.get(reverse("pages:corporate_programme", args=[slug]))
            self.assertContains(response, item["cta"])
        for name in ("corporate_industry", "corporate_programme"):
            self.assertEqual(self.client.get(reverse("pages:"+name, args=["unknown"])).status_code, 404)

    def test_profile_pdf(self):
        SiteSettings.objects.create(company_name="WorldLink Test Company")
        response = self.client.get(reverse("pages:company_profile_pdf"))
        self.assertEqual(response.status_code, 200)
        self.assertEqual(response["Content-Type"], "application/pdf")
        self.assertTrue(response.content.startswith(b"%PDF"))
        self.assertIn("attachment", response["Content-Disposition"])

    def test_prefills(self):
        for purpose, label in (("corporate", "Corporate project"), ("procurement", "Institutional procurement"), ("maintenance", "Maintenance agreement"), ("partnerships", "Reseller or installer")):
            response = self.client.get(reverse("enquiries:contact"), {"purpose": purpose})
            self.assertIn(label, response.context["form"].initial["message"])
        response = self.client.get(reverse("enquiries:contact"), {"purpose": "corporate", "industry": "retail"})
        self.assertEqual(response.context["form"].initial["service"], "cctv")
        self.assertIn("Retail & supermarkets", response.context["form"].initial["message"])
        response = self.client.get(reverse("enquiries:contact"), {"purpose": "support"})
        self.assertIn("Technical support request", response.context["form"].initial["message"])

    def test_sitemap(self):
        response = self.client.get(reverse("sitemap-section", kwargs={"section": "static"}))
        for path in ("/corporate/", "/corporate/industries/retail/", "/corporate/services/procurement/", "/company-profile/"):
            self.assertContains(response, path)
