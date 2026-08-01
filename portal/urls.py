from django.urls import path

from . import views


app_name = "portal"


urlpatterns = [
    path("login/", views.staff_login, name="login"),
    path("logout/", views.staff_logout, name="logout"),
    path("", views.dashboard, name="dashboard"),
    path("dashboard/", views.dashboard, name="dashboard_alias"),
    path("enquiries/", views.inquiry_list, name="inquiry_list"),
    path(
        "enquiries/<int:pk>/",
        views.inquiry_detail,
        name="inquiry_detail",
    ),
    path(
        "enquiries/<int:pk>/update/",
        views.inquiry_update,
        name="inquiry_update",
    ),
    path(
        "enquiries/<int:pk>/notes/add/",
        views.inquiry_add_note,
        name="inquiry_add_note",
    ),
    path(
        "enquiries/<int:pk>/mark-contacted/",
        views.inquiry_mark_contacted,
        name="inquiry_mark_contacted",
    ),
    path(
        "enquiries/<int:pk>/retry-notifications/",
        views.inquiry_retry_notifications,
        name="inquiry_retry_notifications",
    ),
]
