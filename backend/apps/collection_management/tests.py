
from datetime import timedelta

from django.test import TestCase
from django.utils import timezone
from rest_framework.test import APITestCase

from apps.accounts.models import User
from apps.locations.models import Address, ServiceArea
from apps.waste.models import Service
from apps.communications.models import Notification
from .models import CollectionRequest, StatusHistory


class LifecycleTests(TestCase):
    def setUp(self):
        self.user = User.objects.create_user('lifecycle@example.com', 'password123')
        self.address = Address.objects.create(
            owner=self.user,
            label='Home',
            street_address='Block C',
            city='Mombasa',
        )
        self.service = Service.objects.create(name='Basic', pricing_type='FIXED')
        self.request = CollectionRequest.objects.create(
            customer=self.user,
            address=self.address,
            service=self.service,
            requested_for='2030-01-01T10:00:00Z',
        )

    def test_invalid_transition_is_rejected(self):
        with self.assertRaises(ValueError):
            self.request.transition('COMPLETED', self.user)

    def test_valid_transition_is_audited(self):
        self.request.transition('APPROVED', self.user)
        self.assertEqual(self.request.status, 'APPROVED')
        self.assertEqual(self.request.status_history.count(), 1)


class RequestValidationApiTests(APITestCase):
    def setUp(self):
        self.customer = User.objects.create_user(
            'request-customer@example.com', 'password123', roles=['RESIDENT']
        )
        self.other = User.objects.create_user(
            'request-other@example.com', 'password123', roles=['RESIDENT']
        )
        self.business = User.objects.create_user(
            'request-business@example.com', 'password123', roles=['BUSINESS']
        )
        self.collector = User.objects.create_user(
            'request-collector@example.com', 'password123', roles=['COLLECTOR']
        )
        self.admin = User.objects.create_user(
            'request-admin@example.com', 'password123', roles=['ADMIN']
        )
        self.manager = User.objects.create_user(
            'request-manager@example.com', 'password123', roles=['OPS_MANAGER']
        )
        self.superuser = User.objects.create_superuser(
            'request-superuser@example.com', 'password123'
        )

        self.active_area = ServiceArea.objects.create(
            name='Mombasa Area', city='Mombasa'
        )
        self.inactive_area = ServiceArea.objects.create(
            name='Nairobi Area', city='Nairobi', is_active=False
        )

        self.address = Address.objects.create(
            owner=self.customer,
            label='Home',
            street_address='1 Main Road',
            city='Mombasa',
        )
        self.business_address = Address.objects.create(
            owner=self.business,
            label='Business',
            street_address='2 Main Road',
            city='Mombasa',
        )
        self.other_address = Address.objects.create(
            owner=self.other,
            label='Other',
            street_address='3 Main Road',
            city='Mombasa',
        )

        self.service = Service.objects.create(
            name='Active Service', pricing_type='FIXED', is_active=True
        )
        self.inactive = Service.objects.create(
            name='Inactive Service', pricing_type='FIXED', is_active=False
        )

        self.payload = {
            'address': self.address.pk,
            'service': self.service.pk,
            'requested_for': (
                timezone.now() + timedelta(days=1)
            ).isoformat(),
            'notes': 'Please collect carefully.',
        }

    def post(self, user, payload):
        self.client.force_authenticate(user=user)
        return self.client.post(
            '/api/v1/collection-requests/',
            payload,
            format='json',
        )

    def test_city_matching_is_case_insensitive_and_trims_whitespace(self):
        address = Address.objects.create(
            owner=self.customer,
            label='Alternative Home',
            street_address='Nyali Road',
            city='  mOmBaSa  ',
        )

        response = self.post(
            self.customer,
            {**self.payload, 'address': address.pk},
        )

        self.assertEqual(response.status_code, 201, response.data)

    def test_resident_and_business_can_create_requests_in_active_city(self):
        response = self.post(self.customer, self.payload)
        self.assertEqual(response.status_code, 201)
        self.assertEqual(Notification.objects.filter(recipient=self.customer, request_id=response.data['id']).count(), 1)

        response = self.post(
            self.business,
            {**self.payload, 'address': self.business_address.pk},
        )
        self.assertEqual(response.status_code, 201, response.data)

    def test_transition_creates_one_notification_for_each_actual_status_change(self):
        response = self.post(self.customer, self.payload)
        request_id = response.data['id']
        self.client.force_authenticate(user=self.manager)
        response = self.client.post(f'/api/v1/collection-requests/{request_id}/transition/', {'status': 'APPROVED'}, format='json')
        self.assertEqual(response.status_code, 200, response.data)
        self.assertEqual(Notification.objects.filter(request_id=request_id).count(), 2)
        self.assertEqual(len(response.data['status_history']), 1)
        self.assertEqual(response.data['status_history'][0]['to_status'], 'APPROVED')
        self.assertEqual(response.data['status_history'][0]['actor_name'], 'CleanCity team')

    def test_unsupported_city_is_rejected(self):
        unsupported = Address.objects.create(
            owner=self.customer,
            label='Unsupported',
            street_address='4 Road',
            city='Unknown City',
        )
        response = self.post(
            self.customer,
            {**self.payload, 'address': unsupported.pk},
        )
        self.assertEqual(response.status_code, 400)
        self.assertIn(
            'does not currently provide service',
            str(response.data).lower(),
        )

    def test_inactive_service_area_city_is_rejected(self):
        inactive = Address.objects.create(
            owner=self.customer,
            label='Inactive',
            street_address='5 Road',
            city='Nairobi',
        )
        response = self.post(
            self.customer,
            {**self.payload, 'address': inactive.pk},
        )
        self.assertEqual(response.status_code, 400)
        self.assertIn(
            'does not currently provide service',
            str(response.data).lower(),
        )

    def test_inactive_service_is_rejected(self):
        response = self.post(
            self.customer,
            {**self.payload, 'service': self.inactive.pk},
        )
        self.assertEqual(response.status_code, 400)
        self.assertIn('inactive', str(response.data).lower())

    def test_quantity_service_requires_positive_quantity(self):
        quantity_service = Service.objects.create(name='Bulk Service', pricing_type='QUANTITY', is_active=True)
        missing = self.post(self.customer, {**self.payload, 'service': quantity_service.pk})
        self.assertEqual(missing.status_code, 400)
        self.assertIn('quantity', str(missing.data).lower())
        invalid = self.post(self.customer, {**self.payload, 'service': quantity_service.pk, 'quantity': '0'})
        self.assertEqual(invalid.status_code, 400)
        self.assertIn('greater than zero', str(invalid.data).lower())

    def test_missing_requested_date_is_rejected(self):
        response = self.post(
            self.customer,
            {key: value for key, value in self.payload.items() if key != 'requested_for'},
        )
        self.assertEqual(response.status_code, 400)
        self.assertIn('requested_for', response.data)

    def test_collector_admin_manager_and_superuser_cannot_create_requests(self):
        for user in (
            self.collector,
            self.admin,
            self.manager,
            self.superuser,
        ):
            self.assertEqual(self.post(user, self.payload).status_code, 403)

    def test_resident_cannot_transition_their_own_request(self):
        response = self.post(self.customer, self.payload)
        self.client.force_authenticate(user=self.customer)

        response = self.client.post(
            f'/api/v1/collection-requests/{response.data["id"]}/transition/',
            {'status': 'APPROVED'},
            format='json',
        )
        self.assertEqual(response.status_code, 403)

    def test_admin_and_manager_can_transition_requests(self):
        response = self.post(self.customer, self.payload)
        self.client.force_authenticate(user=self.admin)

        transition = self.client.post(
            f'/api/v1/collection-requests/{response.data["id"]}/transition/',
            {'status': 'APPROVED'},
            format='json',
        )
        self.assertEqual(transition.status_code, 200, transition.data)

        response = self.post(self.customer, self.payload)
        self.client.force_authenticate(user=self.manager)

        transition = self.client.post(
            f'/api/v1/collection-requests/{response.data["id"]}/transition/',
            {'status': 'APPROVED'},
            format='json',
        )
        self.assertEqual(transition.status_code, 200, transition.data)

    def test_mixed_customer_and_staff_roles_cannot_create_requests(self):
        mixed = User.objects.create_user(
            'mixed@example.com', 'password123', roles=['RESIDENT', 'ADMIN']
        )
        address = Address.objects.create(
            owner=mixed,
            label='Mixed Home',
            street_address='6 Road',
            city='Mombasa',
        )

        self.assertEqual(
            self.post(
                mixed,
                {**self.payload, 'address': address.pk},
            ).status_code,
            403,
        )

    def test_request_ownership_and_status_are_server_controlled(self):
        response = self.post(
            self.customer,
            {
                **self.payload,
                'customer': self.other.pk,
                'status': 'COMPLETED',
            },
        )

        self.assertEqual(response.status_code, 201, response.data)
        self.assertEqual(response.data['customer'], self.customer.pk)
        self.assertEqual(response.data['status'], 'PENDING')

    def test_delete_returns_405_and_preserves_request_history(self):
        response = self.post(self.customer, self.payload)
        request_id = response.data['id']

        self.client.force_authenticate(user=self.manager)
        transition = self.client.post(
            f'/api/v1/collection-requests/{request_id}/transition/',
            {'status': 'APPROVED'},
            format='json',
        )
        self.assertEqual(transition.status_code, 200, transition.data)

        response = self.client.delete(
            f'/api/v1/collection-requests/{request_id}/'
        )
        self.assertEqual(response.status_code, 405)
        self.assertTrue(
            CollectionRequest.objects.filter(pk=request_id).exists()
        )
        self.assertEqual(
            StatusHistory.objects.filter(request_id=request_id).count(), 1
        )

    def test_customer_can_update_own_pending_request(self):
        response = self.post(self.customer, self.payload)
        self.client.force_authenticate(user=self.customer)

        response = self.client.patch(
            f'/api/v1/collection-requests/{response.data["id"]}/',
            {'notes': 'Updated before review.'},
            format='json',
        )
        self.assertEqual(response.status_code, 200, response.data)
        self.assertEqual(response.data['notes'], 'Updated before review.')

    def test_customer_cannot_update_another_customers_request(self):
        other_response = self.post(
            self.other,
            {**self.payload, 'address': self.other_address.pk},
        )
        self.client.force_authenticate(user=self.customer)

        response = self.client.patch(
            f'/api/v1/collection-requests/{other_response.data["id"]}/',
            {'notes': 'Not mine.'},
            format='json',
        )
        self.assertEqual(response.status_code, 404)

    def test_customer_cannot_update_request_after_it_leaves_pending(self):
        response = self.post(self.customer, self.payload)
        request_id = response.data['id']

        self.client.force_authenticate(user=self.manager)
        transition = self.client.post(
            f'/api/v1/collection-requests/{request_id}/transition/',
            {'status': 'APPROVED'},
            format='json',
        )
        self.assertEqual(transition.status_code, 200, transition.data)

        self.client.force_authenticate(user=self.customer)
        response = self.client.patch(
            f'/api/v1/collection-requests/{request_id}/',
            {'notes': 'Too late.'},
            format='json',
        )
        self.assertEqual(response.status_code, 403)

    def test_operations_staff_can_view_customer_requests(self):
        self.assertEqual(self.post(self.customer, self.payload).status_code, 201)

        self.client.force_authenticate(user=self.manager)
        response = self.client.get('/api/v1/collection-requests/')

        self.assertEqual(response.status_code, 200)
        self.assertEqual(len(response.data['results']), 1)
