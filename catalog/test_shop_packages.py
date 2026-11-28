"""Phase 3 regression tests. Run together with catalog.test_shop_upgrade."""
import json
from decimal import Decimal
from django.test import Client, TestCase
from django.urls import reverse
from .models import CatalogCategory, CatalogProduct, CatalogEnquiry
from .views import BASKET_KEY


class PackageBuilderTests(TestCase):
    @classmethod
    def setUpTestData(cls):
        cls.category = CatalogCategory.objects.create(name='Surveillance')
        cls.camera = CatalogProduct.objects.create(category=cls.category, name='Outdoor Camera', short_description='Outdoor surveillance', specifications='IP67 rating', price=Decimal('85000'))
        cls.recorder = CatalogProduct.objects.create(category=cls.category, name='8-channel DVR', short_description='Recorder', price=Decimal('190000'))
        cls.out = CatalogProduct.objects.create(category=cls.category, name='Unavailable Camera', short_description='Camera', availability='out')
        hidden = CatalogCategory.objects.create(name='Hidden', is_active=False)
        cls.hidden = CatalogProduct.objects.create(category=hidden, name='Hidden Camera', short_description='Camera')
        cls.inactive = CatalogProduct.objects.create(category=cls.category, name='Inactive Camera', short_description='Camera', is_active=False)

    def url(self, kind='cctv'):
        return reverse('catalog:package_detail', kwargs={'kind': kind})

    def test_public_package_pages(self):
        self.assertContains(self.client.get(reverse('catalog:packages')), 'Wi-Fi business')
        self.assertContains(self.client.get(reverse('catalog:shop')), 'Shop complete solutions')
        for kind in ('cctv', 'wifi', 'access', 'fence'):
            self.assertEqual(self.client.get(self.url(kind)).status_code, 200)
        self.assertEqual(self.client.get(self.url('unknown')).status_code, 404)
        page = self.client.get(self.url(), {'camera_count': 8})
        self.assertEqual(page.context['form']['camera_qty'].value(), 8)
        choices = dict(page.context['form'].fields['camera'].choices)
        self.assertIn(str(self.camera.pk), choices)
        for p in (self.out, self.hidden, self.inactive, self.recorder):
            self.assertNotIn(str(p.pk), choices)

    def test_valid_selection_merges_and_uses_live_prices(self):
        basket = reverse('catalog:basket')
        self.client.post(basket, {'action':'add','product_id':self.camera.pk,'quantity':1})
        response = self.client.post(self.url(), {'camera':self.camera.pk,'camera_qty':4,'recorder':self.recorder.pk,'recorder_qty':1,'price':'1'})
        self.assertRedirects(response,basket)
        self.assertEqual(self.client.session[BASKET_KEY], {str(self.camera.pk):5,str(self.recorder.pk):1})
        self.assertEqual(self.client.get(basket).context['estimate'], Decimal('615000'))
        self.assertFalse(CatalogEnquiry.objects.exists())

    def test_invalid_selection_is_atomic(self):
        for bad in (self.hidden,self.out,self.inactive,self.recorder):
            response = self.client.post(self.url(), {'camera':bad.pk,'camera_qty':4,'recorder':self.recorder.pk,'recorder_qty':1})
            self.assertEqual(response.status_code,200)
            self.assertFalse(self.client.session.get(BASKET_KEY))
        for quantity in ('0','1000',''):
            response = self.client.post(self.url(), {'camera':self.camera.pk,'camera_qty':quantity})
            self.assertEqual(response.status_code,200)
            self.assertFalse(self.client.session.get(BASKET_KEY))
        self.assertEqual(Client(enforce_csrf_checks=True).post(self.url(),{'camera':self.camera.pk,'camera_qty':4}).status_code,403)

    def test_specification_search_and_product_schema(self):
        page=self.client.get(reverse('catalog:shop'),{'q':'IP67'})
        self.assertIn(self.camera,list(page.context['hardware_products']))
        result=self.client.get(reverse('catalog:suggestions'),{'q':'IP67'}).json()['results']
        self.assertIn(self.camera.pk,[row['id'] for row in result])
        page=self.client.get(self.camera.get_absolute_url())
        data=json.loads(page.context['product_schema_json'])
        self.assertEqual(data['offers']['priceCurrency'],'TZS')
        self.assertEqual(Decimal(data['offers']['price']),self.camera.price)
        self.assertEqual(data['offers']['availability'],'https://schema.org/InStock')
        self.assertContains(page,'application/ld+json')
        self.camera.price_mode='contact'
        self.camera.save(update_fields=['price_mode'])
        data=json.loads(self.client.get(self.camera.get_absolute_url()).context['product_schema_json'])
        self.assertNotIn('offers',data)
