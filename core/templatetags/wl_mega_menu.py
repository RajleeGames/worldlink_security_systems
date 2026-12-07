"""Read-only navigation groups from the existing public catalogue."""
from collections import OrderedDict

from django import template
from django.db.models import Q
from django.db.utils import OperationalError, ProgrammingError
from django.urls import reverse

from services.models import Service
from products.models import Product

register = template.Library()


def link(label, url, icon='shield', external=False):
    return dict(label=label, url=url, icon=icon, external=external)


def group(label, links):
    return dict(label=label, links=links)


def published(model):
    # Include uncategorised public records, but never records in inactive categories.
    return model.objects.filter(is_active=True).filter(
        Q(category__isnull=True) | Q(category__is_active=True)
    ).select_related('category').order_by('category__order', 'category__name', 'order', 'name')


def category_groups(records, default_label, default_icon):
    groups = OrderedDict()
    for row in records:
        category = row.category.name if row.category else default_label
        # Keep all actual published names; the panel scrolls on shorter screens.
        groups.setdefault(category, []).append(link(
            row.name, row.get_absolute_url(), getattr(row, 'icon', default_icon)
        ))
    return [group(name, links) for name, links in groups.items()]


def records(model):
    try:
        return list(published(model))
    except (OperationalError, ProgrammingError):
        # Fresh install or a database unavailable while rendering an error page.
        return []


@register.inclusion_tag('partials/wl_mega_menu.html')
def wl_services_mega():
    groups = category_groups(records(Service), 'Other services', 'shield')
    if not groups:
        groups = [group('Our solutions', [link('Browse security, networking and automation', reverse('services:list'))])]
    groups.append(group('Explore WorldLink', [
        link('All services', reverse('services:list'), 'grid'),
        link('Equipment shop', reverse('catalog:shop'), 'shop'),
        link('Completed projects', reverse('projects:list'), 'folder'),
        link('Request a quotation', reverse('enquiries:contact'), 'send'),
    ]))
    return {'groups': groups, 'footer_label': 'Explore our services', 'footer_url': reverse('services:list'), 'kind':'services'}


@register.inclusion_tag('partials/wl_mega_menu.html')
def wl_software_mega():
    groups = category_groups(records(Product), 'Business software', 'code')
    groups.append(group('Wi-Fi business', [
        link('WorldLink Hotspot Cloud', 'https://hotspot.worldlinksecurity.co.tz/', 'wifi', True),
        link('Open Hotspot platform', 'https://wifi.worldlinksecurity.co.tz/', 'globe', True),
    ]))
    groups.append(group('Explore software', [
        link('All software products', reverse('products:list'), 'grid'),
        link('Software pricing & equipment', reverse('catalog:shop') + '?section=software', 'shop'),
        link('Discuss your project', reverse('enquiries:contact'), 'send'),
    ]))
    return {'groups': groups, 'footer_label': 'Explore all software', 'footer_url': reverse('products:list'), 'kind':'software'}


# Compact visual shop navigation. Only published catalogue categories/products.
@register.inclusion_tag('partials/wl_shop_menu.html')
def wl_shop_mega():
    from django.db.models import OuterRef, Subquery, Exists
    from django.utils.translation import get_language
    from catalog.models import CatalogCategory, CatalogProduct
    products = CatalogProduct.objects.filter(category_id=OuterRef('pk'), is_active=True)
    photos = products.exclude(primary_image='').exclude(primary_image__isnull=True).order_by('-is_featured', 'order', 'pk')
    categories = []
    try:
        rows = CatalogCategory.objects.filter(is_active=True).annotate(
            has_products=Exists(products), preview=Subquery(photos.values('primary_image')[:1])
        ).filter(has_products=True).order_by('order', 'name')[:4]
        for row in rows:
            image = ''
            try:
                if row.image:
                    image = row.image.url
                elif row.preview:
                    image = CatalogProduct._meta.get_field('primary_image').storage.url(row.preview)
            except (ValueError, NotImplementedError):
                pass
            categories.append({'name': row.name, 'url': row.get_absolute_url(), 'image': image})
    except (OperationalError, ProgrammingError):
        pass
    return {'categories': categories, 'shop_language': 'sw' if get_language() == 'sw' else 'en'}
