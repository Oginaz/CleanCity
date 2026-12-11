from django.core.exceptions import ValidationError
from django.test import TestCase
from rest_framework.test import APITestCase

from apps.accounts.models import User
from .models import Address, ServiceArea


class LocationTests(TestCase):
    def test_initial_operating_cities_are_seeded_active(self):
        self.assertEqual(
            set(ServiceArea.objects.filter(is_active=True).values_list('city', flat=True)),
            {'Mombasa', 'Kilifi', 'Nairobi', 'Kisumu'},
        )

    def test_address_requires_street_address_and_city(self):
        user = User.objects.create_user('address-model@example.com', 'password123')
        address = Address(owner=user, label='Home', street_address='Block C, House 12', city='Mombasa')
        address.full_clean()

    def test_service_area_requires_a_city(self):
        area = ServiceArea(name='Unconfigured', city='')
        with self.assertRaises(ValidationError):
            area.full_clean()


class ServiceAreaApiTests(APITestCase):
    def setUp(self):
        self.resident = User.objects.create_user('area-resident@example.com', 'password123', roles=['RESIDENT'])
        self.admin = User.objects.create_user('area-admin@example.com', 'password123', roles=['ADMIN'])
        self.manager = User.objects.create_user('area-manager@example.com', 'password123', roles=['OPS_MANAGER'])
        self.active = ServiceArea.objects.create(name='Mombasa Area', city='Mombasa')
        self.inactive = ServiceArea.objects.create(name='Eldoret Area', city='Eldoret', is_active=False)
        self.payload = {'name': 'Kisumu Area', 'city': 'Kisumu', 'is_active': True}

    def request(self, method, path, user, payload=None):
        self.client.force_authenticate(user=user)
        return getattr(self.client, method)(path, payload or {}, format='json')

    def test_customers_only_view_active_areas_and_cannot_modify(self):
        response = self.request('get', '/api/v1/service-areas/', self.resident)
        self.assertEqual(response.status_code, 200)
        visible_ids = {area['id'] for area in response.data['results']}
        self.assertIn(self.active.pk, visible_ids)
        self.assertNotIn(self.inactive.pk, visible_ids)
        self.assertEqual(self.request('post', '/api/v1/service-areas/', self.resident, self.payload).status_code, 403)
        self.assertEqual(self.request('patch', f'/api/v1/service-areas/{self.active.pk}/', self.resident, {'name': 'Changed'}).status_code, 403)
        self.assertEqual(self.request('delete', f'/api/v1/service-areas/{self.active.pk}/', self.resident).status_code, 403)
        self.assertEqual(self.request('get', f'/api/v1/service-areas/{self.inactive.pk}/', self.resident).status_code, 404)

    def test_staff_can_configure_and_manage_city_coverage(self):
        response = self.request('patch', f'/api/v1/service-areas/{self.inactive.pk}/', self.manager, {'city': 'Nairobi'})
        self.assertEqual(response.status_code, 200, response.data)
        self.assertEqual(self.request('post', '/api/v1/service-areas/', self.admin, self.payload).status_code, 201)
        self.assertEqual(self.request('delete', f'/api/v1/service-areas/{self.inactive.pk}/', self.admin).status_code, 204)

    def test_api_rejects_service_area_without_city(self):
        response = self.request('post', '/api/v1/service-areas/', self.admin, {'name': 'Missing City', 'is_active': True})
        self.assertEqual(response.status_code, 400, response.data)
        self.assertIn('city', str(response.data).lower())


class AddressValidationApiTests(APITestCase):
    def setUp(self):
        self.owner = User.objects.create_user('address-owner@example.com', 'password123', roles=['RESIDENT'])
        self.other = User.objects.create_user('address-other@example.com', 'password123', roles=['RESIDENT'])
        self.active_area = ServiceArea.objects.create(name='Mombasa Area', city='Mombasa')
        self.inactive_area = ServiceArea.objects.create(name='Eldoret Area', city='Eldoret', is_active=False)
        self.payload = {'label': 'Home', 'street_address': 'Block C, House 12, Nyali Estate', 'city': 'Mombasa', 'instructions': 'Blue gate.'}

    def post(self, user, payload):
        self.client.force_authenticate(user=user)
        return self.client.post('/api/v1/addresses/', payload, format='json')

    def test_customer_can_create_and_edit_simple_address_in_active_city(self):
        response = self.post(self.owner, self.payload)
        self.assertEqual(response.status_code, 201, response.data)
        self.assertEqual(response.data['street_address'], self.payload['street_address'])
        self.assertNotIn('latitude', response.data)
        self.client.force_authenticate(user=self.owner)
        response = self.client.patch(f'/api/v1/addresses/{response.data["id"]}/', {'city': '  mOmBaSa  '}, format='json')
        self.assertEqual(response.status_code, 200, response.data)
        self.assertEqual(response.data['city'], 'mOmBaSa')

    def test_address_creation_rejects_unsupported_city(self):
        response = self.post(self.owner, {**self.payload, 'city': 'Unknown City'})
        self.assertEqual(response.status_code, 400, response.data)

    def test_address_creation_rejects_inactive_city(self):
        response = self.post(self.owner, {**self.payload, 'city': 'Eldoret'})
        self.assertEqual(response.status_code, 400, response.data)

    def test_address_city_change_rejects_unsupported_or_inactive_city(self):
        response = self.post(self.owner, self.payload)
        address_id = response.data['id']
        self.client.force_authenticate(user=self.owner)
        for city in ('Unknown City', 'Eldoret'):
            response = self.client.patch(f'/api/v1/addresses/{address_id}/', {'city': city}, format='json')
            self.assertEqual(response.status_code, 400, response.data)

    def test_legacy_address_allows_unrelated_partial_update_without_city_validation(self):
        address = Address.objects.create(owner=self.owner, label='Legacy', street_address='Old Road', city='Unknown City')
        self.client.force_authenticate(user=self.owner)
        response = self.client.patch(f'/api/v1/addresses/{address.pk}/', {'label': 'Updated legacy'}, format='json')
        self.assertEqual(response.status_code, 200, response.data)
        self.assertEqual(response.data['label'], 'Updated legacy')
        self.assertEqual(response.data['city'], 'Unknown City')

    def test_customers_only_manage_their_own_addresses(self):
        address = Address.objects.create(owner=self.owner, label='Home', street_address='Block C', city='Mombasa')
        self.client.force_authenticate(user=self.other)
        self.assertEqual(self.client.get(f'/api/v1/addresses/{address.pk}/').status_code, 404)
        self.assertEqual(self.client.patch(f'/api/v1/addresses/{address.pk}/', {'label': 'Changed'}, format='json').status_code, 404)
