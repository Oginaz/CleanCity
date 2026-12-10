from datetime import timedelta
from unittest.mock import patch

from django.utils import timezone
from rest_framework.test import APITestCase

from apps.accounts.models import User
from apps.collection_management.models import CollectionRequest, StatusHistory
from apps.locations.models import Address
from apps.waste.models import Service
from .models import Assignment, Team, Vehicle


class AssignmentWorkflowTests(APITestCase):
    def setUp(self):
        self.customer=User.objects.create_user('customer@example.com','password123',roles=['RESIDENT'])
        self.manager=User.objects.create_user('manager@example.com','password123',roles=['OPS_MANAGER'])
        self.admin=User.objects.create_user('admin@example.com','password123',roles=['ADMIN'])
        self.collector=User.objects.create_user('collector@example.com','password123',roles=['COLLECTOR'])
        self.resident=User.objects.create_user('resident2@example.com','password123',roles=['RESIDENT'])
        address=Address.objects.create(owner=self.customer,label='Home',address_line='1 Main Road',city='Nairobi')
        service=Service.objects.create(name='Basic',pricing_type='FIXED')
        self.request=CollectionRequest.objects.create(customer=self.customer,address=address,service=service,requested_for=timezone.now(),status=CollectionRequest.Status.SCHEDULED)
        self.team=Team.objects.create(name='Team A')
        self.team.collectors.add(self.collector)
        self.vehicle=Vehicle.objects.create(registration_number='KCA 001A',capacity='10.00')
        self.start=timezone.now()+timedelta(days=1)
        self.payload={'request':self.request.pk,'team':self.team.pk,'vehicle':self.vehicle.pk,'scheduled_start':self.start.isoformat(),'scheduled_end':(self.start+timedelta(hours=1)).isoformat()}

    def post_assignment(self, user, payload=None):
        self.client.force_authenticate(user=user)
        return self.client.post('/api/v1/assignments/', payload or self.payload, format='json')

    def test_manager_assignment_updates_request_and_history(self):
        response=self.post_assignment(self.manager)
        self.assertEqual(response.status_code,201,response.data)
        assignment=Assignment.objects.get(request=self.request)
        self.request.refresh_from_db()
        history=StatusHistory.objects.get(request=self.request)
        self.assertEqual(self.request.status,CollectionRequest.Status.ASSIGNED)
        self.assertEqual(history.from_status,CollectionRequest.Status.SCHEDULED)
        self.assertEqual(history.to_status,CollectionRequest.Status.ASSIGNED)
        self.assertEqual(history.actor,self.manager)
        self.assertEqual(assignment.assigned_by,self.manager)

    def test_admin_can_assign_and_customers_and_collectors_cannot(self):
        self.assertEqual(self.post_assignment(self.admin).status_code,201)
        for user in (self.resident,self.customer,self.collector):
            other=CollectionRequest.objects.create(customer=self.customer,address=self.request.address,service=self.request.service,requested_for=timezone.now(),status=CollectionRequest.Status.SCHEDULED)
            payload={**self.payload,'request':other.pk}
            self.assertEqual(self.post_assignment(user,payload).status_code,403)

    def test_invalid_request_and_ineligible_team_are_rejected(self):
        response=self.post_assignment(self.manager,{**self.payload,'request':999999})
        self.assertEqual(response.status_code,400)
        invalid_team=Team.objects.create(name='Invalid')
        invalid_team.collectors.add(self.resident)
        response=self.post_assignment(self.manager,{**self.payload,'team':invalid_team.pk})
        self.assertEqual(response.status_code,400)
        inactive_vehicle=Vehicle.objects.create(registration_number='KCB 002B',capacity='10.00',is_active=False)
        response=self.post_assignment(self.manager,{**self.payload,'vehicle':inactive_vehicle.pk})
        self.assertEqual(response.status_code,400)
        self.assertFalse(Assignment.objects.exists())

    def test_request_must_be_scheduled_and_duplicate_is_rejected(self):
        self.request.status=CollectionRequest.Status.APPROVED
        self.request.save(update_fields=['status'])
        self.assertEqual(self.post_assignment(self.manager).status_code,400)
        self.request.status=CollectionRequest.Status.SCHEDULED
        self.request.save(update_fields=['status'])
        self.assertEqual(self.post_assignment(self.manager).status_code,201)
        self.assertEqual(self.post_assignment(self.manager).status_code,400)

    def test_vehicle_conflict_is_rejected(self):
        self.assertEqual(self.post_assignment(self.manager).status_code,201)
        other=CollectionRequest.objects.create(customer=self.customer,address=self.request.address,service=self.request.service,requested_for=timezone.now(),status=CollectionRequest.Status.SCHEDULED)
        response=self.post_assignment(self.manager,{**self.payload,'request':other.pk,'scheduled_start':(self.start+timedelta(minutes=30)).isoformat(),'scheduled_end':(self.start+timedelta(hours=2)).isoformat()})
        self.assertEqual(response.status_code,400)

    def test_collector_conflict_is_rejected_even_with_another_vehicle(self):
        self.assertEqual(self.post_assignment(self.manager).status_code,201)
        other=CollectionRequest.objects.create(customer=self.customer,address=self.request.address,service=self.request.service,requested_for=timezone.now(),status=CollectionRequest.Status.SCHEDULED)
        another_vehicle=Vehicle.objects.create(registration_number='KCC 003C',capacity='10.00')
        response=self.post_assignment(self.manager,{**self.payload,'request':other.pk,'vehicle':another_vehicle.pk,'scheduled_start':(self.start+timedelta(minutes=30)).isoformat(),'scheduled_end':(self.start+timedelta(hours=2)).isoformat()})
        self.assertEqual(response.status_code,400)

    def test_end_time_must_be_after_start_time(self):
        response=self.post_assignment(self.manager,{**self.payload,'scheduled_end':self.start.isoformat()})
        self.assertEqual(response.status_code,400)
        response=self.post_assignment(self.manager,{**self.payload,'scheduled_end':(self.start-timedelta(minutes=1)).isoformat()})
        self.assertEqual(response.status_code,400)
        self.assertFalse(Assignment.objects.exists())

    def test_adjacent_assignments_do_not_conflict(self):
        self.assertEqual(self.post_assignment(self.manager).status_code,201)
        other=CollectionRequest.objects.create(customer=self.customer,address=self.request.address,service=self.request.service,requested_for=timezone.now(),status=CollectionRequest.Status.SCHEDULED)
        adjacent_start=self.start+timedelta(hours=1)
        response=self.post_assignment(self.manager,{**self.payload,'request':other.pk,'scheduled_start':adjacent_start.isoformat(),'scheduled_end':(adjacent_start+timedelta(hours=1)).isoformat()})
        self.assertEqual(response.status_code,201,response.data)

    def test_team_deactivation_is_serialized_and_blocks_assignment(self):
        self.client.force_authenticate(user=self.manager)
        response=self.client.patch(f'/api/v1/teams/{self.team.pk}/',{'is_active':False},format='json')
        self.assertEqual(response.status_code,200,response.data)
        self.assertEqual(self.post_assignment(self.manager).status_code,400)

    def test_team_creation_rejects_inactive_collector(self):
        inactive=User.objects.create_user('inactive@example.com','password123',roles=['COLLECTOR'],is_active=False)
        self.client.force_authenticate(user=self.manager)
        response=self.client.post('/api/v1/teams/',{'name':'Invalid Team','collectors':[inactive.pk]},format='json')
        self.assertEqual(response.status_code,400)
        self.assertIn('inactive',str(response.data).lower())

    def test_team_creation_rejects_non_collector(self):
        self.client.force_authenticate(user=self.manager)
        response=self.client.post('/api/v1/teams/',{'name':'Invalid Team','collectors':[self.resident.pk]},format='json')
        self.assertEqual(response.status_code,400)
        self.assertIn('collector role',str(response.data).lower())

    def test_team_update_rejects_invalid_member(self):
        self.client.force_authenticate(user=self.manager)
        response=self.client.patch(f'/api/v1/teams/{self.team.pk}/',{'collectors':[self.collector.pk,self.resident.pk]},format='json')
        self.assertEqual(response.status_code,400)
        self.assertIn('collector role',str(response.data).lower())

    def test_team_update_accepts_valid_active_collectors(self):
        second_collector=User.objects.create_user('collector2@example.com','password123',roles=['COLLECTOR'])
        self.client.force_authenticate(user=self.manager)
        response=self.client.patch(f'/api/v1/teams/{self.team.pk}/',{'collectors':[self.collector.pk,second_collector.pk]},format='json')
        self.assertEqual(response.status_code,200,response.data)
        self.assertEqual(set(response.data['collectors']),{self.collector.pk,second_collector.pk})

    def test_status_history_failure_rolls_back_assignment_and_status(self):
        self.client.raise_request_exception=False
        with patch('apps.collection_management.models.StatusHistory.objects.create',side_effect=RuntimeError('history failure')):
            response=self.post_assignment(self.manager)
        self.assertEqual(response.status_code,500)
        self.request.refresh_from_db()
        self.assertEqual(self.request.status,CollectionRequest.Status.SCHEDULED)
        self.assertFalse(Assignment.objects.exists())
