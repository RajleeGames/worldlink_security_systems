from django.urls import path
from . import campaign_views
from . import views, local_views, customer_views, corporate_views

app_name = "pages"

urlpatterns = [
    path("", views.home, name="home"),
    path("about/", views.about, name="about"),
    path("certifications/", views.certifications, name="certifications"),
    path("brands/<slug:slug>/", views.brand_detail, name="brand_detail"),
    path("privacy/", views.privacy, name="privacy"),
    path("offers/", campaign_views.offers, name="offers"),
    path("support/", customer_views.support, name="support"),
    path("corporate/", corporate_views.corporate, name="corporate"),
    path("corporate/industries/<slug:slug>/", corporate_views.industry, name="corporate_industry"),
    path("corporate/services/<slug:slug>/", corporate_views.programme, name="corporate_programme"),
    path("company-profile/", corporate_views.profile, name="company_profile"),
    path("company-profile/download/", corporate_views.profile_pdf, name="company_profile_pdf"),
    path("warranty/", customer_views.warranty, name="warranty"),
    path("tools/cctv-calculator/", customer_views.cctv_planner, name="cctv_planner"),
    path("tools/compare/", customer_views.compare, name="equipment_compare"),
    path("service-coverage/", local_views.local_hub, name="local_hub"),
    path("local-services/<slug:slug>/", local_views.local_service, name="local_service"),
    path("reviews/", local_views.reviews, name="reviews"),
    path("reviews/qr.png", local_views.review_qr, name="review_qr"),
]
