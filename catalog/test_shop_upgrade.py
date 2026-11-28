from decimal import Decimal
from unittest.mock import patch
from django.test import TestCase
from django.urls import reverse
from .models import CatalogCategory, CatalogProduct, CatalogEnquiry


class ShopUpgradeTests(TestCase):
    @classmethod
    def setUpTestData(cls):
        cls.category = CatalogCategory.objects.create(name='Networking')
        cls.hidden = CatalogCategory.objects.create(name='Hidden department', is_active=False)
        cls.router = CatalogProduct.objects.create(category=cls.category, name='Router A', brand='MikroTik', price=Decimal('120000'), old_price=Decimal('150000'), short_description='Hotspot router')
        cls.ap = CatalogProduct.objects.create(category=cls.category, name='Outdoor AP', brand='TP-Link', price=Decimal('90000'), short_description='Access point')
        cls.secret = CatalogProduct.objects.create(category=cls.hidden, name='Hidden device', price=1000, short_description='Do not show')

    def test_filters_and_hidden_products(self):
        page = self.client.get(reverse('catalog:shop'), {'section':'hardware','brand':'MikroTik','sale':'1','min_price':'100000'})
        self.assertEqual(page.status_code,200)
        self.assertEqual(list(page.context['hardware_products']),[self.router])
        self.assertNotContains(page,'Hidden device')
        self.assertContains(page,'TZS 120,000')

    def test_sort_and_invalid_price(self):
        page = self.client.get(reverse('catalog:shop'), {'section':'hardware','sort':'price_low','min_price':'NaN'})
        self.assertEqual(list(page.context['hardware_products']),[self.ap,self.router])

    def test_pagination(self):
        CatalogProduct.objects.bulk_create([CatalogProduct(category=self.category,name=f'Extra {i}',slug=f'extra-{i}',short_description='Test') for i in range(26)])
        page = self.client.get(reverse('catalog:shop'), {'section':'hardware','page':2})
        self.assertEqual(page.context['page_obj'].paginator.count,28)
        self.assertEqual(len(page.context['hardware_products']),4)

    def test_basket_add_update_and_request(self):
        url=reverse('catalog:basket')
        self.client.post(url,{'action':'add','product_id':self.router.pk,'quantity':2})
        self.client.post(url,{'action':'update','product_id':self.router.pk,'quantity':3})
        page=self.client.get(url)
        self.assertEqual(page.context['estimate'],Decimal('360000'))
        self.assertEqual(page.context['basket_count'],3)
        with patch('catalog.views.notify_catalog_enquiry') as notify:
            response=self.client.post(url,{'action':'request','name':'Test buyer','phone':'0712345678','quantity':1,'message':'Deliver in Moshi','fulfilment':'delivery','location':'Moshi'})
            self.assertEqual(response.status_code,302)
            enquiry=CatalogEnquiry.objects.get()
            self.assertEqual(enquiry.quantity,3)
            self.assertIn('3 x Router A',enquiry.message)
            self.assertIn('Deliver in Moshi',enquiry.message)
            notify.assert_called_once()
        self.assertEqual(self.client.get(url).context['basket_count'],0)

    def test_inactive_item_and_bad_quantity(self):
        url=reverse('catalog:basket')
        self.assertEqual(self.client.post(url,{'action':'add','product_id':self.secret.pk,'quantity':1}).status_code,404)
        self.client.post(url,{'action':'add','product_id':self.router.pk,'quantity':0})
        self.assertEqual(self.client.get(url).context['basket_count'],0)

    def test_detail_existing_enquiry_still_works(self):
        url=self.router.get_absolute_url()
        self.assertContains(self.client.get(url),'Router A')
        with patch('catalog.views.notify_catalog_enquiry') as notify:
            response=self.client.post(url,{'name':'Test buyer','phone':'0712345678','quantity':2})
            self.assertEqual(response.status_code,302)
            self.assertEqual(CatalogEnquiry.objects.get().hardware_product,self.router)
            notify.assert_called_once()

    def test_live_search_filters_hidden_products(self):
        url=reverse('catalog:suggestions')
        result=self.client.get(url,{'q':'Router'}).json()['results']
        self.assertEqual([r['id'] for r in result],[self.router.pk])
        self.assertEqual(self.client.get(url,{'q':'Hidden'}).json()['results'],[])
        self.assertEqual(self.client.get(url,{'q':'a'}).json()['results'],[])

    def test_basket_api_validates_and_calculates_server_price(self):
        url=reverse('catalog:basket_api')
        self.assertEqual(self.client.get(url).json()['count'],0)
        self.assertEqual(self.client.post(url,{'action':'add','product_id':self.secret.pk,'quantity':1}).status_code,404)
        self.assertEqual(self.client.post(url,{'action':'add','product_id':self.router.pk,'quantity':0}).status_code,400)
        result=self.client.post(url,{'action':'add','product_id':self.router.pk,'quantity':2,'price':'1'}).json()
        self.assertEqual(result['count'],2)
        self.assertEqual(result['estimate'],'TZS 240,000')
        self.assertEqual(self.client.post(url,{'action':'remove','product_id':self.router.pk}).json()['count'],0)

    def test_basket_api_requires_csrf(self):
        from django.test import Client
        self.assertEqual(Client(enforce_csrf_checks=True).post(reverse('catalog:basket_api'),{'action':'add','product_id':self.router.pk}).status_code,403)

    def test_receipt_and_delivery_validation(self):
        from django.test import Client
        from types import SimpleNamespace
        url=reverse('catalog:basket')
        self.client.post(url,{'action':'add','product_id':self.router.pk,'quantity':1})
        data={'action':'request','name':'Test buyer','phone':'0712345678','email':'buyer@example.test','quantity':1,'fulfilment':'delivery'}
        with patch('catalog.views.notify_catalog_enquiry') as notify:
            response=self.client.post(url,data)
            self.assertEqual(response.status_code,200)
            self.assertFalse(CatalogEnquiry.objects.exists())
            notify.assert_not_called()
        data['location']='Moshi'
        with patch('catalog.views.notify_catalog_enquiry',return_value=SimpleNamespace(customer_sms_sent=True,customer_email_sent=False)) as notify:
            response=self.client.post(url,data)
            self.assertRedirects(response,reverse('catalog:receipt'))
            notify.assert_called_once()
        enquiry=CatalogEnquiry.objects.get()
        page=self.client.get(reverse('catalog:receipt'))
        self.assertContains(page,enquiry.reference)
        self.assertContains(page,'Accepted by SMS provider')
        self.assertContains(page,'Email not confirmed as sent')
        self.assertContains(page,'https://wa.me/')
        self.assertNotContains(page,'buyer@example.test')
        self.assertEqual(Client().get(reverse('catalog:receipt')).status_code,302)
        self.assertIn('no-store',page['Cache-Control'])
        with patch('catalog.views.notify_catalog_enquiry') as notify:
            self.client.post(url,data)
            notify.assert_not_called()
        self.assertEqual(CatalogEnquiry.objects.count(),1)

    def test_notification_failure_does_not_lose_request(self):
        url=reverse('catalog:basket')
        self.client.post(url,{'action':'add','product_id':self.ap.pk,'quantity':1})
        with patch('catalog.views.notify_catalog_enquiry',side_effect=RuntimeError('offline')):
            response=self.client.post(url,{'action':'request','name':'Test buyer','phone':'0712345678','quantity':1,'fulfilment':'collection'})
        self.assertRedirects(response,reverse('catalog:receipt'))
        self.assertEqual(CatalogEnquiry.objects.count(),1)
        self.assertContains(self.client.get(reverse('catalog:receipt')),'SMS not confirmed as sent')
