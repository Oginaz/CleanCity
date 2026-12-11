from datetime import timedelta
from unittest.mock import patch

from django.utils import timezone
from rest_framework.test import APITestCase

from apps.accounts.models import User
from apps.collection_management.models import CollectionRequest, StatusHistory
from apps.communications.models import Notification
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
        address=Address.objects.create(owner=self.customer,label='Home',street_address='1 Main Road',city='Mombasa')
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

    def test_team_membership_operations_respect_collector_role_removal(self):
        self.collector.roles=['COLLECTOR','OPS_MANAGER']
        self.collector.save(update_fields=['roles'])
        self.client.force_authenticate(user=self.admin)
        response=self.client.patch(f'/api/v1/users/{self.collector.pk}/',{'roles':['OPS_MANAGER']},format='json')
        self.assertEqual(response.status_code,200,response.data)
        self.team.refresh_from_db()
        self.assertFalse(self.team.collectors.filter(pk=self.collector.pk).exists())

        self.client.force_authenticate(user=self.manager)
        response=self.client.post('/api/v1/teams/',{'name':'Removed Collector Team','collectors':[self.collector.pk]},format='json')
        self.assertEqual(response.status_code,400,response.data)
        response=self.client.patch(f'/api/v1/teams/{self.team.pk}/',{'collectors':[self.collector.pk]},format='json')
        self.assertEqual(response.status_code,400,response.data)

    def test_status_history_failure_rolls_back_assignment_and_status(self):
        self.client.raise_request_exception=False
        with patch('apps.collection_management.models.StatusHistory.objects.create',side_effect=RuntimeError('history failure')):
            response=self.post_assignment(self.manager)
        self.assertEqual(response.status_code,500)
        self.request.refresh_from_db()
        self.assertEqual(self.request.status,CollectionRequest.Status.SCHEDULED)
        self.assertFalse(Assignment.objects.exists())


class CollectorAssignmentApiTests(APITestCase):
    def setUp(self):
        self.customer=User.objects.create_user('collector-customer@example.com','password123',roles=['RESIDENT'],first_name='Customer',last_name='One')
        self.collector=User.objects.create_user('field-collector@example.com','password123',roles=['COLLECTOR'],first_name='Field',last_name='Collector')
        self.other_collector=User.objects.create_user('other-collector@example.com','password123',roles=['COLLECTOR'])
        self.manager=User.objects.create_user('collector-manager@example.com','password123',roles=['OPS_MANAGER'])
        self.admin=User.objects.create_user('collector-admin@example.com','password123',roles=['ADMIN'])
        self.superuser=User.objects.create_superuser('collector-superuser@example.com','password123',roles=[])
        self.resident=User.objects.create_user('collector-resident@example.com','password123',roles=['RESIDENT'])
        self.business=User.objects.create_user('collector-business@example.com','password123',roles=['BUSINESS'])
        address=Address.objects.create(owner=self.customer,label='Home',street_address='1 Main Road',city='Mombasa')
        service=Service.objects.create(name='Collector Basic',pricing_type='FIXED')
        self.team=Team.objects.create(name='Collector Team')
        self.team.collectors.add(self.collector)
        self.other_team=Team.objects.create(name='Other Team')
        self.other_team.collectors.add(self.other_collector)
        self.vehicle=Vehicle.objects.create(registration_number='KCD 101D',capacity='10.00')
        self.other_vehicle=Vehicle.objects.create(registration_number='KCE 102E',capacity='10.00')
        start=timezone.now()+timedelta(days=2)
        request=CollectionRequest.objects.create(customer=self.customer,address=address,service=service,requested_for=start,status=CollectionRequest.Status.ASSIGNED)
        other_request=CollectionRequest.objects.create(customer=self.customer,address=address,service=service,requested_for=start+timedelta(days=1),status=CollectionRequest.Status.ASSIGNED)
        self.assignment=Assignment.objects.create(request=request,team=self.team,vehicle=self.vehicle,scheduled_start=start,scheduled_end=start+timedelta(hours=1),assigned_by=self.manager)
        self.other_assignment=Assignment.objects.create(request=other_request,team=self.other_team,vehicle=self.other_vehicle,scheduled_start=start,scheduled_end=start+timedelta(hours=1),assigned_by=self.manager)

    def collector_request(self,method,path,user=None):
        self.client.force_authenticate(user=user or self.collector)
        return getattr(self.client,method)(path,format='json')

    def test_collector_lists_only_assignments_from_their_teams(self):
        response=self.collector_request('get','/api/v1/collector/assignments/')
        self.assertEqual(response.status_code,200,response.data)
        self.assertEqual([item['id'] for item in response.data['results']],[self.assignment.pk])
        item=response.data['results'][0]
        self.assertEqual(item['request']['customer']['first_name'],'Customer')
        self.assertEqual(item['team']['name'],'Collector Team')
        self.assertEqual(item['vehicle']['registration_number'],'KCD 101D')

    def test_collector_cannot_retrieve_another_teams_assignment(self):
        response=self.collector_request('get',f'/api/v1/collector/assignments/{self.other_assignment.pk}/')
        self.assertEqual(response.status_code,404)

    def test_collector_cannot_start_nonexistent_assignment(self):
        response=self.collector_request('post','/api/v1/collector/assignments/999999/start/')
        self.assertEqual(response.status_code,404)

    def test_collector_can_retrieve_authorized_assignment(self):
        response=self.collector_request('get',f'/api/v1/collector/assignments/{self.assignment.pk}/')
        self.assertEqual(response.status_code,200,response.data)
        self.assertEqual(response.data['id'],self.assignment.pk)

    def test_collector_can_start_assignment_and_history_records_actor(self):
        response=self.collector_request('post',f'/api/v1/collector/assignments/{self.assignment.pk}/start/')
        self.assertEqual(response.status_code,200,response.data)
        self.assignment.request.refresh_from_db()
        history=StatusHistory.objects.get(request=self.assignment.request)
        self.assertEqual(self.assignment.request.status,CollectionRequest.Status.IN_PROGRESS)
        self.assertEqual(history.from_status,CollectionRequest.Status.ASSIGNED)
        self.assertEqual(history.to_status,CollectionRequest.Status.IN_PROGRESS)
        self.assertEqual(history.actor,self.collector)
        self.assertEqual(response.data['request']['status'],CollectionRequest.Status.IN_PROGRESS)
        self.assertTrue(Notification.objects.filter(
            recipient=self.customer,
            request=self.assignment.request,
            title='Collection started',
        ).exists())

    def test_collector_cannot_start_in_progress_or_completed_assignment(self):
        self.assignment.request.status=CollectionRequest.Status.IN_PROGRESS
        self.assignment.request.save(update_fields=['status'])
        response=self.collector_request('post',f'/api/v1/collector/assignments/{self.assignment.pk}/start/')
        self.assertEqual(response.status_code,400)
        self.assignment.request.status=CollectionRequest.Status.COMPLETED
        self.assignment.request.save(update_fields=['status'])
        response=self.collector_request('post',f'/api/v1/collector/assignments/{self.assignment.pk}/start/')
        self.assertEqual(response.status_code,400)

    def test_collector_can_complete_in_progress_assignment(self):
        self.assignment.request.status=CollectionRequest.Status.IN_PROGRESS
        self.assignment.request.save(update_fields=['status'])
        response=self.collector_request('post',f'/api/v1/collector/assignments/{self.assignment.pk}/complete/')
        self.assertEqual(response.status_code,200,response.data)
        self.assignment.request.refresh_from_db()
        self.assertEqual(self.assignment.request.status,CollectionRequest.Status.COMPLETED)
        self.assertEqual(response.data['request']['status'],CollectionRequest.Status.COMPLETED)
        self.assertTrue(Notification.objects.filter(
            recipient=self.customer,
            request=self.assignment.request,
            title='Collection completed',
        ).exists())

    def test_collector_cannot_complete_assignment_not_started(self):
        response=self.collector_request('post',f'/api/v1/collector/assignments/{self.assignment.pk}/complete/')
        self.assertEqual(response.status_code,400)

    def test_complete_history_records_collector_actor(self):
        self.assignment.request.status=CollectionRequest.Status.IN_PROGRESS
        self.assignment.request.save(update_fields=['status'])
        self.collector_request('post',f'/api/v1/collector/assignments/{self.assignment.pk}/complete/')
        history=StatusHistory.objects.get(request=self.assignment.request)
        self.assertEqual(history.actor,self.collector)
        self.assertEqual(history.to_status,CollectionRequest.Status.COMPLETED)

    def test_non_collectors_cannot_access_collector_endpoints(self):
        for user in (self.resident,self.business,self.manager,self.admin,self.superuser):
            response=self.collector_request('get','/api/v1/collector/assignments/',user=user)
            self.assertEqual(response.status_code,403)

    def test_failed_transition_rolls_back_status_and_history(self):
        self.client.raise_request_exception=False
        with patch('apps.collection_management.models.StatusHistory.objects.create',side_effect=RuntimeError('history failure')):
            response=self.collector_request('post',f'/api/v1/collector/assignments/{self.assignment.pk}/start/')
        self.assertEqual(response.status_code,500)
        self.assignment.request.refresh_from_db()
        self.assertEqual(self.assignment.request.status,CollectionRequest.Status.ASSIGNED)
        self.assertFalse(StatusHistory.objects.filter(request=self.assignment.request).exists())
