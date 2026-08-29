import json

from django.test import TestCase, override_settings
from django.urls import reverse

from .models import WebsiteVisitor


@override_settings(
    WORLDLINK_ANALYTICS_REQUIRE_CONSENT=True,
    SESSION_COOKIE_SECURE=False,
)
class CookieConsentTests(TestCase):
    def test_necessary_choice_does_not_create_visitor(self):
        response = self.client.post(
            reverse("visitor_analytics:consent"),
            data=json.dumps(
                {
                    "choice": "necessary",
                    "path": "/",
                }
            ),
            content_type="application/json",
        )

        self.assertEqual(response.status_code, 200)
        self.assertEqual(
            WebsiteVisitor.objects.count(),
            0,
        )

    def test_analytics_choice_creates_visitor(self):
        response = self.client.post(
            reverse("visitor_analytics:consent"),
            data=json.dumps(
                {
                    "choice": "analytics",
                    "path": "/",
                }
            ),
            content_type="application/json",
            HTTP_USER_AGENT=(
                "Mozilla/5.0 Windows NT 10.0 "
                "Chrome/120.0"
            ),
            REMOTE_ADDR="127.0.0.1",
        )

        self.assertEqual(response.status_code, 200)
        self.assertEqual(
            WebsiteVisitor.objects.count(),
            1,
        )
        self.assertIn(
            "wl_visitor_id",
            response.cookies,
        )
