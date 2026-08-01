from django.urls import path

from . import views


app_name = "quotations"


urlpatterns = [
    path("", views.quotation_list, name="list"),
    path("create/", views.quotation_create, name="create"),
    path("defaults/", views.quotation_defaults, name="defaults"),
    path("<int:pk>/", views.quotation_detail, name="detail"),
    path("<int:pk>/edit/", views.quotation_update, name="update"),
    path("<int:pk>/print/", views.quotation_print, name="print"),
    path("<int:pk>/pdf/", views.quotation_pdf, name="pdf"),
    path(
        "<int:pk>/status/<str:status>/",
        views.quotation_set_status,
        name="set_status",
    ),
    path(
        "<int:pk>/notes/add/",
        views.quotation_add_note,
        name="add_note",
    ),
]
