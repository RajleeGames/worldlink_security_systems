from decimal import Decimal, InvalidOperation
from urllib.parse import urlencode
import logging
import re
from django import forms
from django.http import JsonResponse
from django.views.decorators.http import require_GET
from core.context_processors import site_context
from .templatetags.catalog_tags import tzs

from django.contrib import messages
from django.core.paginator import Paginator
from django.db.models import F, Q, Count
from django.shortcuts import get_object_or_404, redirect, render
from django.urls import reverse
from django.views.decorators.http import require_http_methods
from django.views.decorators.cache import never_cache

from products.models import Product as SoftwareProduct
from .forms import CatalogEnquiryForm
from .package_builder import package_cards, product_schema
from .models import CatalogCategory, CatalogEnquiry, CatalogProduct, SoftwarePricing
from .services.notifications import notify_catalog_enquiry

BASKET_KEY = 'wl_shop_quote_basket_v1'
MAX_ITEMS = 30
MAX_QUANTITY = 999
logger = logging.getLogger(__name__)


class OrderRequestForm(CatalogEnquiryForm):
    fulfilment = forms.ChoiceField(label='Collection or delivery', choices=[('collection', 'Collect from WorldLink'), ('delivery', 'Request delivery')])
    location = forms.CharField(label='Delivery town / location', max_length=200, required=False)

    def clean(self):
        data = super().clean()
        if data.get('fulfilment') == 'delivery' and not data.get('location'):
            self.add_error('location', 'Enter the delivery location.')
        return data


def price_text(product):
    if product.price_mode == 'contact' or product.price is None:
        return 'Request price'
    return ('From ' if product.price_mode == 'from' else '') + tzs(product.price)


def item_data(product):
    return {'id': product.pk, 'name': product.name, 'url': product.get_absolute_url(),
            'image': product.primary_image.url if product.primary_image else '',
            'brand': product.brand, 'model': product.model_number,
            'stock': product.public_stock_label, 'price': price_text(product),
            'description': product.short_description}


def basket_details(items):
    products = {str(p.pk): p for p in public_hardware().filter(pk__in=[int(k) for k in items])}
    rows, estimate, all_fixed = [], Decimal('0'), True
    for key, quantity in items.items():
        product = products.get(key)
        if not product:
            continue
        subtotal = product.price * quantity if product.price_mode == 'fixed' and product.price is not None else None
        if subtotal is None:
            all_fixed = False
        else:
            estimate += subtotal
        rows.append({'product': product, 'quantity': quantity, 'subtotal': subtotal})
    return rows, estimate, all_fixed, sorted(set(items) - set(products))


def basket_payload(request):
    items = read_basket(request)
    rows, estimate, all_fixed, missing = basket_details(items)
    return {'count': sum(items.values()), 'estimate': tzs(estimate), 'all_fixed': all_fixed,
            'missing': missing, 'rows': [dict(item_data(row['product']), quantity=row['quantity'],
                subtotal=tzs(row['subtotal']) if row['subtotal'] is not None else 'To be confirmed') for row in rows]}


@never_cache
@require_GET
def suggestions(request):
    query = (request.GET.get('q') or '').strip()[:160]
    if len(query) < 2:
        return JsonResponse({'results': []})
    hardware = public_hardware()
    software = SoftwareProduct.objects.filter(is_active=True).select_related('category')
    for token in query.split()[:12]:
        hardware = hardware.filter(Q(name__icontains=token) | Q(brand__icontains=token) | Q(sku__icontains=token) | Q(model_number__icontains=token) | Q(short_description__icontains=token) | Q(specifications__icontains=token) | Q(key_features__icontains=token) | Q(category__name__icontains=token))
        software = software.filter(Q(name__icontains=token) | Q(short_description__icontains=token) | Q(overview__icontains=token) | Q(category__name__icontains=token))
    results = [item_data(p) for p in hardware[:8]]
    results += [{'name': p.name, 'url': p.get_absolute_url(), 'image': (p.screenshot.url if p.screenshot else p.hero_image.url if p.hero_image else ''), 'brand': 'WorldLink software', 'price': 'View solution'} for p in software[:4]]
    return JsonResponse({'results': results})


@never_cache
@require_http_methods(['GET', 'POST'])
def basket_api(request):
    if request.method == 'POST':
        items = read_basket(request)
        action = request.POST.get('action')
        try:
            pk = int(request.POST.get('product_id', ''))
            if not 0 < pk < 2**63 or action not in ('add', 'update', 'remove'):
                raise ValueError
            key = str(pk)
            if action == 'remove':
                items.pop(key, None)
            else:
                if not public_hardware().filter(pk=pk).exists():
                    return JsonResponse({'error': 'This product is no longer available.'}, status=404)
                quantity = int(request.POST.get('quantity', '1'))
                if not 1 <= quantity <= MAX_QUANTITY:
                    raise ValueError
                if key not in items and len(items) >= MAX_ITEMS:
                    return JsonResponse({'error': 'Maximum 30 different products.'}, status=400)
                items[key] = min(MAX_QUANTITY, items.get(key, 0) + quantity) if action == 'add' else quantity
            request.session[BASKET_KEY] = items
        except (ValueError, TypeError, OverflowError):
            return JsonResponse({'error': 'Enter a valid quantity between 1 and 999.'}, status=400)
    return JsonResponse(basket_payload(request))


def send_receipt(request, enquiry):
    # Save happens before notification; failures never erase the request.
    try:
        result = notify_catalog_enquiry(enquiry)
    except Exception:
        logger.exception('Shop request %s notification failed', enquiry.pk)
        result = None
    request.session['wl_shop_last_receipt'] = {
        'reference': enquiry.reference,
        'sms': bool(getattr(result, 'customer_sms_sent', False)),
        'email': bool(getattr(result, 'customer_email_sent', False)),
        'email_provided': bool(enquiry.email),
    }


@never_cache
@require_GET
def receipt(request):
    data = request.session.get('wl_shop_last_receipt')
    if not isinstance(data, dict) or not data.get('reference'):
        return redirect('catalog:shop')
    site = site_context(request)['site_settings']
    number = site.get('whatsapp_number', '') if isinstance(site, dict) else getattr(site, 'whatsapp_number', '')
    digits = re.sub(r'[^0-9]', '', str(number or '255780850748'))
    if digits.startswith('0') and len(digits) == 10:
        digits = '255' + digits[1:]
    if not 8 <= len(digits) <= 15 or digits.startswith('0'):
        digits = '255780850748'
    whatsapp = 'https://wa.me/' + digits + '?' + urlencode({'text': 'Hello WorldLink, please confirm my shop order request ' + data['reference'] + '. Thank you.'})
    return render(request, 'catalog/receipt.html', {'receipt': data, 'whatsapp_url': whatsapp, 'basket_count': sum(read_basket(request).values()), 'page_robots': 'noindex,nofollow', 'page_title': 'Request received | WorldLink Shop'})



def public_hardware():
    return CatalogProduct.objects.filter(is_active=True, category__is_active=True).select_related('category')


def read_basket(request):
    raw = request.session.get(BASKET_KEY, {})
    if not isinstance(raw, dict):
        return {}
    clean = {}
    for key, value in list(raw.items())[:MAX_ITEMS]:
        try:
            pk, quantity = int(key), int(value)
            if 0 < pk < 2**63 and 1 <= quantity <= MAX_QUANTITY:
                clean[str(pk)] = quantity
        except (ValueError, TypeError, OverflowError):
            continue
    return clean


def amount(value):
    try:
        result = Decimal(value)
        if result.is_finite() and 0 <= result <= Decimal('999999999999.99'):
            return result.quantize(Decimal('0.01'))
    except (InvalidOperation, TypeError, ValueError):
        pass
    return None


def shop(request):
    query = (request.GET.get('q') or '').strip()[:160]
    category_slug = (request.GET.get('category') or '').strip()[:140]
    section = request.GET.get('section', 'all')
    if section not in ('all', 'hardware', 'software'):
        section = 'all'
    categories = CatalogCategory.objects.filter(is_active=True).annotate(
        item_count=Count('products', filter=Q(products__is_active=True)))
    hardware = public_hardware()
    software = SoftwareProduct.objects.filter(is_active=True).select_related('category')
    active_category = categories.filter(slug=category_slug).first() if category_slug else None
    brand = (request.GET.get('brand') or '').strip()[:100]
    availability = request.GET.get('stock', '')
    if availability not in CatalogProduct.Availability.values:
        availability = ''
    minimum = amount(request.GET.get('min_price'))
    maximum = amount(request.GET.get('max_price'))
    if minimum is not None and maximum is not None and minimum > maximum:
        minimum, maximum = maximum, minimum
    sale = request.GET.get('sale') == '1'
    sort = request.GET.get('sort', 'recommended')
    orders = {'recommended': ('order', '-is_featured', 'name', 'pk'),
              'newest': ('-created_at', '-pk'), 'name': ('name', 'pk'),
              'price_low': (F('price').asc(nulls_last=True), 'pk'),
              'price_high': (F('price').desc(nulls_last=True), 'pk')}
    if sort not in orders:
        sort = 'recommended'
    if query:
        for token in query.split()[:12]:
            hardware = hardware.filter(Q(name__icontains=token) | Q(brand__icontains=token) |
                Q(sku__icontains=token) | Q(model_number__icontains=token) |
                Q(short_description__icontains=token) | Q(specifications__icontains=token) |
                Q(key_features__icontains=token) | Q(category__name__icontains=token))
            software = software.filter(Q(name__icontains=token) | Q(short_description__icontains=token) |
                Q(overview__icontains=token) | Q(category__name__icontains=token))
    if active_category:
        hardware = hardware.filter(category=active_category)
    brands = list(hardware.exclude(brand='').order_by('brand').values_list('brand', flat=True).distinct())
    if brand:
        hardware = hardware.filter(brand__iexact=brand)
    if availability:
        hardware = hardware.filter(availability=availability)
    if minimum is not None:
        hardware = hardware.exclude(price_mode='contact').filter(price__gte=minimum)
    if maximum is not None:
        hardware = hardware.exclude(price_mode='contact').filter(price__lte=maximum)
    if sale:
        hardware = hardware.filter(price_mode='fixed', price__isnull=False, old_price__gt=F('price'))
    hardware_filters = bool(active_category or brand or availability or minimum is not None or maximum is not None or sale)
    if section == 'software':
        hardware = hardware.none()
    elif section == 'hardware' or hardware_filters:
        software = software.none()
    hardware = hardware.order_by(*orders[sort])
    page = Paginator(hardware, 24).get_page(request.GET.get('page'))
    software_page = Paginator(software, 12).get_page(request.GET.get('software_page'))
    software_items = list(software_page.object_list)
    pricing = {row.product_id: row for row in SoftwarePricing.objects.filter(product_id__in=[p.pk for p in software_items])}
    software_cards = [{'product': p, 'pricing': pricing.get(p.pk)} for p in software_items]
    # Preserve current GET filters on every page link, without carrying stale page numbers.
    params = request.GET.copy()
    params.pop('page', None)
    params.pop('software_page', None)
    flash_deals, best_sellers = [], []
    if not query and not hardware_filters and section == 'all' and sort == 'recommended' and page.number == 1:
        from django.utils import timezone
        now = timezone.now()
        candidates = public_hardware().filter(flash_starts_at__lte=now, flash_ends_at__gt=now, price_mode='fixed', price__isnull=False, old_price__gt=F('price')).exclude(availability__in=('out','order')).order_by('order','name')
        flash_deals = [p for p in candidates if p.active_flash_deal][:4]
        best_sellers = [p for p in public_hardware().filter(best_seller=True).exclude(best_seller_evidence='').exclude(availability__in=('out','order')).order_by('order','name') if p.public_best_seller and p.public_stock_status in ('in_stock','limited')][:4]
    featured = []
    if not query and not hardware_filters and section == 'all' and sort == 'recommended' and page.number == 1:
        featured = list(public_hardware().exclude(primary_image__isnull=True).exclude(primary_image='').order_by('-is_featured', 'order', 'name')[:1])
        if not featured:
            featured = list(public_hardware().order_by('-is_featured', 'order', 'name')[:1])
    return render(request, 'catalog/shop.html', {
        'categories': categories, 'hardware_products': page.object_list, 'page_obj': page,
        'software_page': software_page, 'software_cards': software_cards, 'query': query,
        'active_category': active_category, 'section': section, 'brands': brands, 'brand': brand,
        'stock': availability, 'stock_choices': CatalogProduct.Availability.choices,
        'min_price': minimum, 'max_price': maximum, 'sale': sale, 'sort': sort,
        'featured_hardware': featured, 'filter_query': params.urlencode(),
        'equipment_packages': package_cards(public_hardware) if featured else [],
        'flash_deals': flash_deals, 'best_sellers': best_sellers,
        'basket_count': sum(read_basket(request).values()),
        'page_title': 'WorldLink Shop | Security, networking and software',
        'page_description': 'Shop CCTV, networking, access control, automation and WorldLink software in Tanzania. Browse prices, stock and request a quotation.',
    })


def product_detail(request, slug):
    product = get_object_or_404(public_hardware().prefetch_related('gallery'), slug=slug)
    related = public_hardware().filter(category=product.category).exclude(pk=product.pk)[:4]
    form = CatalogEnquiryForm(request.POST or None)
    if request.method == 'POST' and form.is_valid():
        enquiry = form.save(commit=False)
        enquiry.item_type = CatalogEnquiry.ItemType.HARDWARE
        enquiry.hardware_product = product
        enquiry.save()
        send_receipt(request, enquiry)
        return redirect('catalog:receipt')
    return render(request, 'catalog/product_detail.html', {
        'product': product, 'related_products': related, 'enquiry_form': form,
        'published_reviews': product.shop_reviews.filter(is_published=True)[:12],
        'basket_count': sum(read_basket(request).values()),
        'page_title': product.seo_title or product.name,
        'page_description': product.seo_description or product.short_description,
        'page_og_type': 'product',
        'product_schema_json': product_schema(request, product),
        'page_og_image_url': request.build_absolute_uri(product.primary_image.url) if product.primary_image else '',
    })


@never_cache
@require_http_methods(['GET', 'POST'])
def basket(request):
    items = read_basket(request)
    action = request.POST.get('action') if request.method == 'POST' else None
    if action in ('add', 'update', 'remove'):
        try:
            pk = int(request.POST.get('product_id', ''))
            if not 0 < pk < 2**63:
                raise ValueError
            key = str(pk)
            if action == 'remove':
                items.pop(key, None)
            else:
                get_object_or_404(public_hardware(), pk=pk)
                quantity = int(request.POST.get('quantity', '1'))
                if not 1 <= quantity <= MAX_QUANTITY:
                    raise ValueError
                if key not in items and len(items) >= MAX_ITEMS:
                    messages.error(request, 'Your quote basket can contain up to 30 different products.')
                    return redirect('catalog:basket')
                items[key] = min(MAX_QUANTITY, items.get(key, 0) + quantity) if action == 'add' else quantity
                messages.success(request, 'Quote basket updated.')
            request.session[BASKET_KEY] = items
        except (ValueError, TypeError, OverflowError):
            messages.error(request, 'Enter a valid quantity between 1 and 999.')
        return redirect('catalog:basket')
    rows, estimate, all_fixed, missing = basket_details(items)
    form = OrderRequestForm(request.POST if action == 'request' else None, initial={'quantity': 1, 'fulfilment': 'collection'})
    if action == 'request':
        if missing:
            messages.error(request, 'Some items are no longer available. Remove unavailable items before submitting.')
        elif not rows:
            messages.error(request, 'Add at least one product before requesting a quotation.')
        elif form.is_valid():
            enquiry = form.save(commit=False)
            enquiry.item_type = CatalogEnquiry.ItemType.GENERAL
            enquiry.quantity = sum(row['quantity'] for row in rows)
            # Resolve names, quantities and prices on the server; never trust browser totals.
            lines = ['Order request (awaiting confirmation; no online payment):', 'Fulfilment: ' + form.cleaned_data['fulfilment'], 'Location: ' + (form.cleaned_data.get('location') or 'Not specified')]
            for row in rows:
                p = row['product']
                price = f'TZS {p.price:,.2f}' if p.price is not None and p.price_mode != 'contact' else 'Request price'
                lines.append(f"{row['quantity']} x {p.name} [ID {p.pk}; {p.price_mode}; {price}; {p.get_availability_display()}]")
            enquiry.message = '\n'.join(lines) + '\n\nCustomer message:\n' + (enquiry.message or '')
            enquiry.save()
            request.session[BASKET_KEY] = {}
            send_receipt(request, enquiry)
            return redirect('catalog:receipt')
    return render(request, 'catalog/basket.html', {'rows': rows, 'missing_items': sorted(missing),
        'estimate': estimate, 'all_fixed': all_fixed, 'enquiry_form': form,
        'basket_count': sum(items.values()), 'page_robots': 'noindex,follow', 'page_title': 'Quote basket | WorldLink Shop'})
