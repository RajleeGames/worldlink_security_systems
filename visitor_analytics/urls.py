from django.urls import path

from . import views


app_name = "visitor_analytics"

urlpatterns = [
    path(
        "privacy/consent/",
        views.cookie_consent,
        name="consent",
    ),
    path(
        "portal/analytics/",
        views.analytics_dashboard,
        name="dashboard",
    ),
    path(
        "portal/analytics/visitors/<uuid:visitor_id>/",
        views.visitor_detail,
        name="visitor_detail",
    ),
]
