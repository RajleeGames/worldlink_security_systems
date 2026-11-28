from django.urls import path
from . import views
from .package_builder import packages

app_name = 'catalog'
urlpatterns = [
    path('', views.shop, name='shop'),
    path('search/suggestions/', views.suggestions, name='suggestions'),
    path('basket/data/', views.basket_api, name='basket_api'),
    path('request/received/', views.receipt, name='receipt'),
    path('basket/', views.basket, name='basket'),
    path('packages/', packages, name='packages'),
    path('packages/<slug:kind>/', packages, name='package_detail'),
    path('product/<slug:slug>/', views.product_detail, name='product_detail'),
]
