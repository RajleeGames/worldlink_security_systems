"""Guided quotation selections, not pre-certified compatible bundles.
No models or migrations: choices always come from the live public catalogue.
"""
import json
import re
from collections import Counter
from django import forms
from django.conf import settings
from urllib.parse import urljoin
from django.contrib import messages
from django.db.models import Q
from django.http import Http404
from django.shortcuts import redirect, render
from django.utils.safestring import mark_safe
from django.views.decorators.cache import never_cache
from django.views.decorators.http import require_http_methods
from .templatetags.catalog_tags import tzs

# (key, label, name/model keywords, quantity, selection guidance)
CCTV_ROLES = (
    ('camera', 'Security cameras', ('camera', 'eyeball', 'turret'), 4, 'Choose the camera type, resolution and mounting style.'),
    ('recorder', 'DVR / NVR recorder', ('dvr', 'nvr', 'xvr', 'recorder'), 1, 'Confirm analogue or IP technology, channel count and camera support.'),
    ('storage', 'Surveillance storage', ('hdd', 'hard drive', 'hard disk', 'skyhawk', 'purple'), 1, 'Recording duration determines storage capacity.'),
    ('power', 'Power supply / PoE switch', ('power supply', 'poe switch', 'poe injector', 'adapter'), 1, 'Match power requirements and the selected recorder/cameras.'),
    ('cable', 'Cable and connectors', ('coaxial', 'rg59', 'cat5e', 'cat6', 'bnc', 'rj45'), 1, 'Cable length, connectors and outdoor rating require a site check.'),
)
PACKAGES = {
    'cctv': dict(title='CCTV surveillance', subtitle='4, 8 or 16 cameras', description='Plan cameras, a recorder, storage, power and cabling for your property.', roles=CCTV_ROLES, icon='camera', note='Camera count is a starting point, not a recorder capacity guarantee. We verify video standard, resolution, channels, power and storage before supply.'),
    'wifi': dict(title='Wi-Fi business', subtitle='Internet hotspot equipment', description='Build a networking request for your Wi-Fi voucher business.', icon='wifi', roles=(
        ('router','Router / gateway',('router','gateway','hex','hap'),1,'Choose a supported router for your intended setup.'),
        ('ap','Wireless access points',('access point','eap225','eap110','eap610','eap650','outdoor ap','indoor ap'),1,'Coverage and device/controller support must be checked.'),
        ('switch','PoE / network switch',('switch','poe injector'),1,'Match the access point power standard and total PoE budget.'),
        ('cable','Network cabling',('cat5e','cat6','rj45','ethernet cable'),1,'Measure the cable runs first.'),
    ),note='MikroTik and TP-Link Omada are supported through specific integrations. Hardware, firmware, controller and ISP requirements must be confirmed. The platform subscription is separate from the hardware quote.'),
    'access': dict(title='Access control',subtitle='Smart door entry',description='Select readers, locking equipment and accessories for controlled entry.',icon='lock',roles=(
        ('reader','Reader / biometric terminal',('fingerprint','biometric','card reader','access control terminal'),1,'Choose the authentication method and controller requirements.'),
        ('lock','Door lock',('magnetic lock','electromagnetic lock','maglock','electric strike','electric lock'),1,'Confirm door material and emergency egress requirements.'),
        ('power','Power supply',('power supply','power adapter'),1,'Match lock and reader voltage/current.'),
        ('exit','Exit button / door sensor',('exit button','exit switch','door sensor','door contact'),1,'Confirm emergency exit and safety requirements.'),
    ),note='An installer must verify door hardware, emergency egress, fire safety and power before installation.'),
    'fence': dict(title='Electric fence',subtitle='Perimeter protection',description='Request a site-specific energizer, wire and fence accessories.',icon='shield',roles=(
        ('energizer','Fence energizer',('energizer','energiser'),1,'Size the energizer for the site and applicable safety standards.'),
        ('wire','Fence wire',('fence wire','high tensile wire'),1,'Determine wire length after measuring the perimeter.'),
        ('insulator','Insulators / brackets',('insulator','fence bracket'),1,'Choose hardware appropriate to the fence design.'),
        ('sign','Warning signage',('warning sign','fence sign'),1,'Confirm required safety signage and installation.'),
    ),note='A qualified installer must assess the site and local safety requirements. This selection is a quotation request, not installation instructions.'),
}


def matching_products(public_hardware, terms):
    # Match whole keyword boundaries in names/models, not description mentions.
    pattern = r'(^|[^a-z0-9])(' + '|'.join(re.escape(term) for term in terms) + r')([^a-z0-9]|$)'
    return public_hardware().filter(Q(name__iregex=pattern) | Q(model_number__iregex=pattern)).exclude(availability='out').order_by('-is_featured', 'name', 'pk')


def package_cards(public_hardware):
    cards = []
    for key, package in PACKAGES.items():
        image_product = matching_products(public_hardware, package['roles'][0][2]).exclude(primary_image='').exclude(primary_image__isnull=True).first()
        cards.append(dict(package, key=key, image_product=image_product))
    return cards


@never_cache
@require_http_methods(['GET','POST'])
def packages(request, kind=''):
    # Late import keeps this module independent from the existing views' import order.
    from .views import public_hardware, read_basket, BASKET_KEY, MAX_ITEMS, MAX_QUANTITY, price_text
    if kind and kind not in PACKAGES:
        raise Http404
    if not kind:
        if request.method == 'POST':
            from django.http import HttpResponseNotAllowed
            return HttpResponseNotAllowed(['GET'])
        return render(request,'catalog/packages.html',{'packages':package_cards(public_hardware),'basket_count':sum(read_basket(request).values()),'page_title':'Equipment packages | WorldLink Shop','page_description':'Plan CCTV, Wi-Fi, access control and electric fence equipment. Request a tailored WorldLink quotation.'})
    package = PACKAGES[kind]
    try:
        count = int(request.POST.get('camera_count', request.GET.get('camera_count', '4')))
    except (ValueError, TypeError):
        count = 4
    if count not in (4,8,16):
        count = 4
    form = forms.Form(request.POST if request.method == 'POST' else None)
    rows = []
    for key,label,terms,qty,hint in package['roles']:
        options = list(matching_products(public_hardware, terms)[:80])
        # Explicit selection, with stock and current price. No auto-chosen devices.
        choices = [('', 'Choose an item / skip for now')] + [(str(p.pk), f'{p.name} — {price_text(p)} · {p.public_stock_label}') for p in options]
        form.fields[key] = forms.ChoiceField(label=label, choices=choices, required=False)
        form.fields[key+'_qty'] = forms.IntegerField(label='Quantity',min_value=1,max_value=MAX_QUANTITY,initial=count if key=='camera' else qty,required=False)
        rows.append({'key':key,'label':label,'hint':hint,'options':options,'default_qty':count if key=='camera' else qty})
    error = ''
    if request.method == 'POST' and form.is_valid():
        selected = Counter()
        for row in rows:
            pk = form.cleaned_data.get(row['key'])
            if pk:
                qty = form.cleaned_data.get(row['key']+'_qty')
                if qty is None:
                    form.add_error(row['key']+'_qty','Enter a quantity for the selected item.')
                else:
                    selected[pk] += qty
        if not selected:
            error='Choose at least one product, or contact our team for a tailored quotation.'
        elif not form.errors:
            basket = read_basket(request)
            merged = Counter(basket)
            merged.update(selected)
            if len(merged)>MAX_ITEMS or any(v>MAX_QUANTITY for v in merged.values()):
                error='The selection exceeds the basket limits. Reduce quantities or remove items first.'
            else:
                # Commit the entire selection once after every field validates.
                request.session[BASKET_KEY] = dict(merged)
                messages.success(request,'Package selections added to your quote basket. Our technical team will verify compatibility and final pricing.')
                return redirect('catalog:basket')
    for row in rows:
        row['field']=form[row['key']]
        row['quantity']=form[row['key']+'_qty']
        chosen=str(row['field'].value() or '')
        row['preview']=next((p for p in row['options'] if str(p.pk)==chosen),None) or next((p for p in row['options'] if p.primary_image),None)
    return render(request,'catalog/package_detail.html',{'package':package,'kind':kind,'rows':rows,'form':form,'error':error,'camera_count':count,'basket_count':sum(read_basket(request).values()),'page_title':package['title']+' packages | WorldLink Shop','page_description':package['description']})


def product_schema(request, product):
    # JSON-LD uses the same published data as the visible product page.
    base = str(getattr(settings, 'SITE_BASE_URL', '') or '').strip()
    def absolute(value):
        return urljoin(base.rstrip('/') + '/', value) if base else request.build_absolute_uri(value)
    data={'@context':'https://schema.org','@type':'Product','name':product.name,'description':product.short_description,'url':absolute(product.get_absolute_url())}
    if product.primary_image:
        data['image']=absolute(product.primary_image.url)
    if product.brand:
        data['brand']={'@type':'Brand','name':product.brand}
    if product.sku:
        data['sku']=product.sku
    if product.model_number:
        data['model']=product.model_number
    if product.price_mode=='fixed' and product.price is not None:
        stock={'in_stock':'InStock','limited':'LimitedAvailability','order':'BackOrder','out':'OutOfStock'}
        data['offers']={'@type':'Offer','url':data['url'],'price':format(product.price,'f'),'priceCurrency':'TZS','seller':{'@type':'Organization','name':'WorldLink Security Systems'}}
        if product.public_stock_status in stock:
            data['offers']['availability'] = 'https://schema.org/' + stock[product.public_stock_status]
    return mark_safe(json.dumps(data,ensure_ascii=False).replace('<','\\u003c').replace('>','\\u003e').replace('&','\\u0026'))
