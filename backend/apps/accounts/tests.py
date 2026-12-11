from django.core import mail
from django.contrib.auth.tokens import default_token_generator
from django.test import TestCase, override_settings
from django.utils.encoding import force_bytes
from django.utils.http import urlsafe_base64_encode
from django.utils import timezone
from datetime import timedelta
from unittest.mock import patch
from .models import StaffRoleAuditLog, User
from rest_framework_simplejwt.token_blacklist.models import BlacklistedToken, OutstandingToken
from rest_framework_simplejwt.tokens import AccessToken, RefreshToken
from rest_framework_simplejwt.settings import api_settings
from apps.collection_management.models import CollectionRequest
from apps.locations.models import Address
from apps.operations.models import Assignment, Team, Vehicle
from apps.waste.models import Service
from rest_framework.test import APITestCase
class UserTests(TestCase):
 def test_registration_uses_email_and_role(self):
  user=User.objects.create_user('resident@example.com','safe-password',roles=['RESIDENT'])
  self.assertEqual(user.email,'resident@example.com'); self.assertTrue(user.check_password('safe-password')); self.assertTrue(user.has_role('RESIDENT'))
class RegistrationApiTests(APITestCase):
 def test_public_registration_rejects_staff_role(self):
  response=self.client.post('/api/v1/auth/register/',{'email':'staff@example.com','password':'Safer-Password-123!','first_name':'Staff','last_name':'User','role':'ADMIN'},format='json')
  self.assertEqual(response.status_code,400)
 def test_public_registration_creates_customer(self):
  response=self.client.post('/api/v1/auth/register/',{'email':'new@example.com','password':'Safer-Password-123!','first_name':'New','last_name':'Customer','role':'BUSINESS'},format='json')
  self.assertEqual(response.status_code,201,response.data); self.assertEqual(User.objects.get(email='new@example.com').roles,['BUSINESS'])


class CollectorManagementApiTests(APITestCase):
 def setUp(self):
  self.admin=User.objects.create_user('collector-management-admin@example.com','password123',roles=['ADMIN'])
  self.manager=User.objects.create_user('collector-management-manager@example.com','password123',roles=['OPS_MANAGER'])
  self.resident=User.objects.create_user('collector-management-resident@example.com','password123',roles=['RESIDENT'])
  self.collector_payload={'email':'new-collector@example.com','password':'Safer-Password-123!','first_name':'New','last_name':'Collector'}

 def request(self,method,path,user,payload=None):
  self.client.force_authenticate(user=user)
  return getattr(self.client,method)(path,payload or {},format='json')

 def test_collector_account_creation_is_not_available_through_collector_endpoint(self):
  response=self.request('post','/api/v1/collectors/',self.admin,self.collector_payload)
  self.assertEqual(response.status_code,405,response.data)
  self.assertFalse(User.objects.filter(email='new-collector@example.com').exists())
  response=self.request('post','/api/v1/collectors/',self.manager,self.collector_payload)
  self.assertEqual(response.status_code,405,response.data)

 def test_staff_can_search_and_activate_or_deactivate_collectors(self):
  collector=User.objects.create_user('managed-collector@example.com','password123',roles=['COLLECTOR'])
  response=self.request('get','/api/v1/collectors/?search=managed-collector',self.manager)
  self.assertEqual(response.status_code,200)
  self.assertEqual(response.data['results'][0]['id'],collector.pk)
  response=self.request('patch',f'/api/v1/collectors/{collector.pk}/',self.manager,{'first_name':'Updated','phone':'0712345678'})
  self.assertEqual(response.status_code,200,response.data)
  collector.refresh_from_db()
  self.assertEqual(collector.first_name,'Updated')
  self.assertEqual(collector.phone,'0712345678')
  response=self.request('patch',f'/api/v1/collectors/{collector.pk}/',self.admin,{'is_active':False})
  self.assertEqual(response.status_code,200,response.data)
  self.assertFalse(response.data['is_active'])
  response=self.request('patch',f'/api/v1/collectors/{collector.pk}/',self.manager,{'is_active':True})
  self.assertEqual(response.status_code,200,response.data)
  self.assertTrue(response.data['is_active'])

 def test_collector_deactivation_invalidates_access_and_refresh_tokens(self):
  collector=User.objects.create_user('collector-token-invalidation@example.com','password123',roles=['COLLECTOR'])
  login=self.client.post('/api/v1/auth/login/',{'email':collector.email,'password':'password123'},format='json')
  self.assertEqual(login.status_code,200,login.data)
  access,refresh=login.data['access'],login.data['refresh']
  self.assertEqual(collector.auth_version,1)

  response=self.request('patch',f'/api/v1/collectors/{collector.pk}/',self.admin,{'is_active':False})
  self.assertEqual(response.status_code,200,response.data)
  collector.refresh_from_db()
  self.assertEqual(collector.auth_version,2)
  self.client.force_authenticate(user=None)
  self.assertEqual(self.client.get('/api/v1/auth/me/',HTTP_AUTHORIZATION=f'Bearer {access}').status_code,401)
  self.assertEqual(self.client.post('/api/v1/auth/refresh/',{'refresh':refresh},format='json').status_code,401)

 def test_staff_cannot_change_collector_password_through_collector_endpoint(self):
  collector=User.objects.create_user('password-protected-collector@example.com','original-password',roles=['COLLECTOR'])
  original_hash=collector.password
  for user in (self.admin,self.manager):
   response=self.request('patch',f'/api/v1/collectors/{collector.pk}/',user,{'password':'replacement-password'})
   self.assertEqual(response.status_code,400,response.data)
   self.assertIn('password',response.data)
   collector.refresh_from_db()
   self.assertEqual(collector.password,original_hash)
   self.assertTrue(collector.check_password('original-password'))

 def test_collector_accounts_cannot_be_deleted(self):
  collector=User.objects.create_user('undeletable-collector@example.com','password123',roles=['COLLECTOR'])
  response=self.request('delete',f'/api/v1/collectors/{collector.pk}/',self.admin)
  self.assertEqual(response.status_code,405)
  self.assertTrue(User.objects.filter(pk=collector.pk).exists())

 def test_sqlite_collector_lookup_requires_exact_role(self):
  exact=User.objects.create_user('exact-collector@example.com','password123',roles=['COLLECTOR','OPS_MANAGER'])
  substring=User.objects.create_user('substring-role@example.com','password123',roles=['NOT_COLLECTOR'])
  self.client.force_authenticate(user=self.manager)
  response=self.client.get('/api/v1/collectors/')
  ids={item['id'] for item in response.data['results']}
  self.assertIn(exact.pk,ids)
  self.assertNotIn(substring.pk,ids)

 def test_unauthorized_users_cannot_manage_collectors(self):
  self.assertEqual(self.request('get','/api/v1/collectors/',self.resident).status_code,403)
  self.assertEqual(self.request('post','/api/v1/collectors/',self.resident,self.collector_payload).status_code,403)


class UserManagementApiTests(APITestCase):
 def setUp(self):
  self.admin=User.objects.create_user('user-admin@example.com','password123',roles=['ADMIN'])
  self.manager=User.objects.create_user('user-manager@example.com','password123',roles=['OPS_MANAGER'])
  self.collector=User.objects.create_user('user-collector@example.com','password123',roles=['COLLECTOR'])
  self.resident=User.objects.create_user('user-resident@example.com','password123',roles=['RESIDENT'],first_name='Resident',last_name='User',phone='0712345678')
  self.business=User.objects.create_user('user-business@example.com','password123',roles=['BUSINESS'],is_active=False)

 def request(self,method,path,user,payload=None):
  self.client.force_authenticate(user=user)
  return getattr(self.client,method)(path,payload or {},format='json')

 def login(self,user):
  user.refresh_from_db()
  response=self.client.post('/api/v1/auth/login/',{'email':user.email,'password':'password123'},format='json')
  self.assertEqual(response.status_code,200,response.data)
  self.assertEqual(RefreshToken(response.data['refresh'])['auth_version'],user.auth_version)
  self.assertEqual(AccessToken(response.data['access'])['auth_version'],user.auth_version)
  return response.data

 def test_deactivation_revokes_all_outstanding_refresh_tokens(self):
  first=self.login(self.resident)['refresh']
  second=self.login(self.resident)['refresh']
  self.assertEqual(OutstandingToken.objects.filter(user=self.resident).count(),2)
  response=self.request('patch',f'/api/v1/users/{self.resident.pk}/',self.admin,{'is_active':False})
  self.assertEqual(response.status_code,200,response.data)
  self.assertEqual(BlacklistedToken.objects.filter(token__user=self.resident).count(),2)
  for refresh in (first,second):
   refresh_response=self.client.post('/api/v1/auth/refresh/',{'refresh':refresh},format='json')
   self.assertEqual(refresh_response.status_code,401,refresh_response.data)

 def test_reactivation_does_not_restore_old_tokens_but_new_login_works(self):
  old_tokens=self.login(self.resident)
  old_access,old_refresh=old_tokens['access'],old_tokens['refresh']
  self.assertEqual(self.request('patch',f'/api/v1/users/{self.resident.pk}/',self.admin,{'is_active':False}).status_code,200)
  self.assertEqual(self.request('patch',f'/api/v1/users/{self.resident.pk}/',self.admin,{'is_active':True}).status_code,200)
  old_response=self.client.post('/api/v1/auth/refresh/',{'refresh':old_refresh},format='json')
  self.assertEqual(old_response.status_code,401,old_response.data)
  self.client.force_authenticate(user=None)
  self.assertEqual(self.client.get('/api/v1/auth/me/',HTTP_AUTHORIZATION=f'Bearer {old_access}').status_code,401)
  new_tokens=self.login(self.resident)
  new_response=self.client.post('/api/v1/auth/refresh/',{'refresh':new_tokens['refresh']},format='json')
  self.assertEqual(new_response.status_code,200,new_response.data)
  self.client.force_authenticate(user=None)
  self.assertEqual(self.client.get('/api/v1/auth/me/',HTTP_AUTHORIZATION=f"Bearer {new_response.data['access']}").status_code,200)

 def test_deactivation_does_not_revoke_another_users_tokens(self):
  other=User.objects.create_user('other-token-user@example.com','password123',roles=['RESIDENT'])
  other_tokens=self.login(other)
  other_access,other_refresh=other_tokens['access'],other_tokens['refresh']
  self.assertEqual(self.request('patch',f'/api/v1/users/{self.resident.pk}/',self.admin,{'is_active':False}).status_code,200)
  self.assertFalse(BlacklistedToken.objects.filter(token__user=other).exists())
  self.client.force_authenticate(user=None)
  self.assertEqual(self.client.get('/api/v1/auth/me/',HTTP_AUTHORIZATION=f'Bearer {other_access}').status_code,200)
  response=self.client.post('/api/v1/auth/refresh/',{'refresh':other_refresh},format='json')
  self.assertEqual(response.status_code,200,response.data)

 def test_ordinary_account_update_does_not_revoke_tokens(self):
  refresh=self.login(self.resident)['refresh']
  self.resident.refresh_from_db()
  original_version=self.resident.auth_version
  response=self.request('patch',f'/api/v1/users/{self.resident.pk}/',self.admin,{'roles':['RESIDENT']})
  self.assertEqual(response.status_code,200,response.data)
  self.resident.refresh_from_db()
  self.assertEqual(self.resident.auth_version,original_version)
  self.assertFalse(BlacklistedToken.objects.filter(token__user=self.resident).exists())
  self.assertEqual(self.client.post('/api/v1/auth/refresh/',{'refresh':refresh},format='json').status_code,200)

 def test_refresh_rejects_token_for_nonexistent_user(self):
  refresh=RefreshToken(self.login(self.resident)['refresh'])
  refresh[api_settings.USER_ID_CLAIM]='999999999'
  response=self.client.post('/api/v1/auth/refresh/',{'refresh':str(refresh)},format='json')
  self.assertEqual(response.status_code,401,response.data)

 def test_refresh_rejects_token_for_inactive_user(self):
  refresh=self.login(self.resident)['refresh']
  self.resident.is_active=False
  self.resident.save(update_fields=['is_active'])
  response=self.client.post('/api/v1/auth/refresh/',{'refresh':refresh},format='json')
  self.assertEqual(response.status_code,401,response.data)

 def test_refresh_rejects_token_with_missing_authentication_version(self):
  refresh=RefreshToken(self.login(self.resident)['refresh'])
  del refresh['auth_version']
  response=self.client.post('/api/v1/auth/refresh/',{'refresh':str(refresh)},format='json')
  self.assertEqual(response.status_code,401,response.data)

 def test_refresh_rejects_token_with_incorrect_authentication_version(self):
  refresh=RefreshToken(self.login(self.resident)['refresh'])
  refresh['auth_version']=self.resident.auth_version+1
  response=self.client.post('/api/v1/auth/refresh/',{'refresh':str(refresh)},format='json')
  self.assertEqual(response.status_code,401,response.data)

 def test_inactive_account_access_tokens_cannot_authorize_requests(self):
  access=self.login(self.resident)['access']
  self.assertEqual(self.request('patch',f'/api/v1/users/{self.resident.pk}/',self.admin,{'is_active':False}).status_code,200)
  self.client.force_authenticate(user=None)
  response=self.client.get('/api/v1/auth/me/',HTTP_AUTHORIZATION=f'Bearer {access}')
  self.assertEqual(response.status_code,401,response.data)

 def test_failed_deactivation_rolls_back_account_and_token_state(self):
  refresh=self.login(self.resident)['refresh']
  original_version=self.resident.auth_version
  self.client.raise_request_exception=False
  with patch('apps.accounts.services.revoke_user_refresh_tokens',side_effect=RuntimeError('revocation failed')):
   response=self.request('patch',f'/api/v1/users/{self.resident.pk}/',self.admin,{'is_active':False})
  self.assertEqual(response.status_code,500)
  self.resident.refresh_from_db()
  self.assertTrue(self.resident.is_active)
  self.assertEqual(self.resident.auth_version,original_version)
  self.assertFalse(BlacklistedToken.objects.filter(token__user=self.resident).exists())
  self.assertEqual(self.client.post('/api/v1/auth/refresh/',{'refresh':refresh},format='json').status_code,200)

 def test_admin_can_list_retrieve_and_filter_users(self):
  response=self.request('get','/api/v1/users/',self.admin)
  self.assertEqual(response.status_code,200)
  self.assertEqual({item['email'] for item in response.data['results']},{self.admin.email,self.manager.email,self.collector.email,self.resident.email,self.business.email})
  response=self.request('get',f'/api/v1/users/{self.resident.pk}/',self.admin)
  self.assertEqual(response.status_code,200)
  response=self.request('get','/api/v1/users/?search=0712345678',self.admin)
  self.assertEqual([item['id'] for item in response.data['results']],[self.resident.pk])
  response=self.request('get','/api/v1/users/?role=COLLECTOR&is_active=true',self.admin)
  self.assertEqual([item['id'] for item in response.data['results']],[self.collector.pk])

 def test_only_admin_can_manage_users(self):
  for user in (self.manager,self.collector,self.resident,self.business):
   self.assertEqual(self.request('get','/api/v1/users/',user).status_code,403)

 def test_admin_can_replace_and_remove_valid_roles_and_toggle_activation(self):
  response=self.request('patch',f'/api/v1/users/{self.resident.pk}/',self.admin,{'is_active':False})
  self.assertEqual(response.status_code,200,response.data)
  self.assertEqual(response.data['roles'],['RESIDENT'])
  self.assertFalse(response.data['is_active'])
  response=self.request('patch',f'/api/v1/users/{self.resident.pk}/',self.admin,{'is_active':True})
  self.assertEqual(response.status_code,200,response.data)
  self.assertEqual(response.data['roles'],['RESIDENT'])
  self.assertTrue(response.data['is_active'])

 def test_customer_roles_cannot_be_changed_or_converted_to_staff(self):
  for roles in (['BUSINESS'], ['COLLECTOR'], []):
   response=self.request('patch',f'/api/v1/users/{self.resident.pk}/',self.admin,{'roles':roles})
   self.assertEqual(response.status_code,400,response.data)

 def test_staff_accounts_cannot_be_converted_to_customers(self):
  response=self.request('patch',f'/api/v1/users/{self.collector.pk}/',self.admin,{'roles':['RESIDENT']})
  self.assertEqual(response.status_code,400,response.data)

 def test_admin_can_change_staff_roles_and_successful_changes_are_audited(self):
  response=self.request('patch',f'/api/v1/users/{self.manager.pk}/',self.admin,{'roles':['OPS_MANAGER','COLLECTOR']})
  self.assertEqual(response.status_code,200,response.data)
  first=StaffRoleAuditLog.objects.get(target=self.manager)
  self.assertEqual(first.actor,self.admin)
  self.assertEqual(first.previous_roles,['OPS_MANAGER'])
  self.assertEqual(first.new_roles,['OPS_MANAGER','COLLECTOR'])

  response=self.request('patch',f'/api/v1/users/{self.manager.pk}/',self.admin,{'roles':['OPS_MANAGER']})
  self.assertEqual(response.status_code,200,response.data)
  self.assertEqual(StaffRoleAuditLog.objects.filter(target=self.manager).count(),2)

 def test_only_active_explicit_admin_can_assign_or_remove_admin(self):
  target=User.objects.create_user('role-target@example.com','password123',roles=['OPS_MANAGER'])
  superuser=User.objects.create_superuser('role-superuser@example.com','password123',roles=[])
  response=self.request('patch',f'/api/v1/users/{target.pk}/',superuser,{'roles':['OPS_MANAGER','ADMIN']})
  self.assertEqual(response.status_code,400,response.data)

  inactive_admin=User.objects.create_user('inactive-role-admin@example.com','password123',roles=['ADMIN'],is_active=False)
  response=self.request('patch',f'/api/v1/users/{target.pk}/',inactive_admin,{'roles':['OPS_MANAGER','ADMIN']})
  self.assertEqual(response.status_code,403,response.data)

  response=self.request('patch',f'/api/v1/users/{target.pk}/',self.admin,{'roles':['OPS_MANAGER','ADMIN']})
  self.assertEqual(response.status_code,200,response.data)
  response=self.request('patch',f'/api/v1/users/{target.pk}/',superuser,{'roles':['OPS_MANAGER']})
  self.assertEqual(response.status_code,400,response.data)

 def _assignment_for_collector(self,collector,status,index):
  address=Address.objects.create(owner=self.resident,label=f'Work {index}',street_address=f'{index} Main Road',city='Mombasa')
  service=Service.objects.create(name=f'Role service {index}',pricing_type='FIXED')
  team=Team.objects.create(name=f'Role team {index}')
  team.collectors.add(collector)
  vehicle=Vehicle.objects.create(registration_number=f'ROLE-{index:03d}',capacity='10.00')
  request=CollectionRequest.objects.create(customer=self.resident,address=address,service=service,requested_for=timezone.now()+timedelta(days=2),status=status)
  assignment=Assignment.objects.create(request=request,team=team,vehicle=vehicle,scheduled_start=timezone.now()+timedelta(days=2),scheduled_end=timezone.now()+timedelta(days=2,minutes=30),assigned_by=self.admin)
  return team,assignment

 def test_collector_removal_is_blocked_for_outstanding_assignments(self):
  for index,status in enumerate((CollectionRequest.Status.ASSIGNED,CollectionRequest.Status.IN_PROGRESS),start=1):
   collector=User.objects.create_user(f'outstanding-{index}@example.com','password123',roles=['COLLECTOR','OPS_MANAGER'])
   team,assignment=self._assignment_for_collector(collector,status,index)
   before_audits=StaffRoleAuditLog.objects.filter(target=collector).count()
   response=self.request('patch',f'/api/v1/users/{collector.pk}/',self.admin,{'roles':['OPS_MANAGER']})
   self.assertEqual(response.status_code,400,response.data)
   collector.refresh_from_db()
   self.assertEqual(collector.roles,['COLLECTOR','OPS_MANAGER'])
   self.assertTrue(team.collectors.filter(pk=collector.pk).exists())
   self.assertTrue(Assignment.objects.filter(pk=assignment.pk).exists())
   self.assertEqual(StaffRoleAuditLog.objects.filter(target=collector).count(),before_audits)

 def test_collector_removal_cleans_up_teams_and_preserves_history(self):
  collector=User.objects.create_user('resolved-collector@example.com','password123',roles=['COLLECTOR','OPS_MANAGER'])
  first_team,first_assignment=self._assignment_for_collector(collector,CollectionRequest.Status.COMPLETED,10)
  second_team,second_assignment=self._assignment_for_collector(collector,CollectionRequest.Status.CANCELLED,11)
  response=self.request('patch',f'/api/v1/users/{collector.pk}/',self.admin,{'roles':['OPS_MANAGER']})
  self.assertEqual(response.status_code,200,response.data)
  collector.refresh_from_db()
  self.assertEqual(collector.roles,['OPS_MANAGER'])
  self.assertFalse(collector.teams.exists())
  self.assertEqual(Assignment.objects.filter(pk__in=[first_assignment.pk,second_assignment.pk]).count(),2)
  self.assertTrue(first_team.assignments.filter(pk=first_assignment.pk).exists())
  self.assertTrue(second_team.assignments.filter(pk=second_assignment.pk).exists())
  audit=StaffRoleAuditLog.objects.get(target=collector)
  self.assertEqual(audit.previous_roles,['COLLECTOR','OPS_MANAGER'])
  self.assertEqual(audit.new_roles,['OPS_MANAGER'])

 def test_invalid_duplicate_and_malformed_roles_are_rejected(self):
  for roles in (['ADMIN','ADMIN'],['NOT_A_ROLE'],None,'ADMIN'):
   response=self.request('patch',f'/api/v1/users/{self.resident.pk}/',self.admin,{'roles':roles})
   self.assertEqual(response.status_code,400,response.data)

 def test_privileged_and_unsupported_fields_are_rejected(self):
  for field in ('is_superuser','is_staff','password','permissions','email'):
   response=self.request('patch',f'/api/v1/users/{self.resident.pk}/',self.admin,{field:True})
   self.assertEqual(response.status_code,400,response.data)

 def test_superuser_accounts_are_not_editable(self):
  superuser=User.objects.create_superuser('protected-superuser@example.com','password123')
  response=self.request('patch',f'/api/v1/users/{superuser.pk}/',self.admin,{'is_active':False})
  self.assertEqual(response.status_code,400,response.data)

 def test_last_active_administrator_cannot_be_deactivated_or_demoted(self):
  User.objects.create_superuser('non-admin-superuser@example.com','password123',roles=[])
  response=self.request('patch',f'/api/v1/users/{self.admin.pk}/',self.admin,{'is_active':False})
  self.assertEqual(response.status_code,400,response.data)
  response=self.request('patch',f'/api/v1/users/{self.admin.pk}/',self.admin,{'roles':['OPS_MANAGER']})
  self.assertEqual(response.status_code,400,response.data)

 def test_superuser_with_explicit_admin_role_counts_as_active_administrator(self):
  User.objects.create_superuser('admin-superuser@example.com','password123',roles=['ADMIN'])
  response=self.request('patch',f'/api/v1/users/{self.admin.pk}/',self.admin,{'roles':['OPS_MANAGER']})
  self.assertEqual(response.status_code,200,response.data)

 def test_another_active_administrator_can_be_deactivated_or_demoted(self):
  other=User.objects.create_user('other-admin@example.com','password123',roles=['ADMIN'])
  response=self.request('patch',f'/api/v1/users/{other.pk}/',self.admin,{'is_active':False})
  self.assertEqual(response.status_code,200,response.data)
  other.is_active=True; other.save(update_fields=['is_active'])
  response=self.request('patch',f'/api/v1/users/{other.pk}/',self.admin,{'roles':['OPS_MANAGER']})
  self.assertEqual(response.status_code,200,response.data)


@override_settings(EMAIL_BACKEND='django.core.mail.backends.locmem.EmailBackend', FRONTEND_BASE_URL='https://app.example.test')
class StaffInvitationApiTests(APITestCase):
 def setUp(self):
  self.admin=User.objects.create_user('invitation-admin@example.com','password123',roles=['ADMIN'])
  self.manager=User.objects.create_user('invitation-manager@example.com','password123',roles=['OPS_MANAGER'])

 def invite(self,user,payload):
  self.client.force_authenticate(user=user)
  return self.client.post('/api/v1/auth/staff-invitations/',payload,format='json')

 def setup_password(self,user,password='A-strong-password-123!'):
  uid=urlsafe_base64_encode(force_bytes(user.pk))
  token=default_token_generator.make_token(user)
  return self.client.post('/api/v1/auth/staff-password-setup/',{'uid':uid,'token':token,'password':password},format='json')

 def test_admin_can_invite_staff_without_creating_a_password(self):
  with self.captureOnCommitCallbacks(execute=True):
   response=self.invite(self.admin,{'first_name':'New','last_name':'Manager','email':'new-manager@example.com','phone':'0712345678','roles':['OPS_MANAGER']})
  self.assertEqual(response.status_code,201,response.data)
  user=User.objects.get(email='new-manager@example.com')
  self.assertEqual(user.roles,['OPS_MANAGER'])
  self.assertTrue(user.has_usable_password() is False)
  self.assertEqual(len(mail.outbox),1)
  self.assertIn('staff-password-setup',mail.outbox[0].body)
  self.assertNotIn('A-strong-password-123!',mail.outbox[0].body)

 def test_only_admin_can_invite_staff_and_admins(self):
  payload={'first_name':'Staff','last_name':'User','email':'staff-invite@example.com','roles':['COLLECTOR']}
  self.assertEqual(self.invite(self.manager,payload).status_code,403)
  self.assertEqual(self.invite(self.manager,{**payload,'email':'manager-admin-invite@example.com','roles':['ADMIN']}).status_code,403)
  self.assertEqual(self.invite(self.admin,{**payload,'email':'admin-invite@example.com','roles':['ADMIN']}).status_code,201)

 def test_invitation_rejects_customer_roles_duplicate_roles_and_duplicate_email(self):
  base={'first_name':'Staff','last_name':'User','email':'duplicate@example.com','roles':['COLLECTOR']}
  for roles in (['RESIDENT'],['COLLECTOR','COLLECTOR'],['COLLECTOR','RESIDENT']):
   response=self.invite(self.admin,{**base,'email':f'{roles[0].lower()}@example.com','roles':roles})
   self.assertEqual(response.status_code,400,response.data)
  self.assertEqual(self.invite(self.admin,base).status_code,201)
  self.assertEqual(self.invite(self.admin,{**base,'email':'DUPLICATE@example.com'}).status_code,400)

 def test_password_setup_succeeds_once_and_invalid_tokens_fail(self):
  self.assertEqual(self.invite(self.admin,{'first_name':'Collector','last_name':'One','email':'setup@example.com','roles':['COLLECTOR']}).status_code,201)
  user=User.objects.get(email='setup@example.com')
  uid=urlsafe_base64_encode(force_bytes(user.pk))
  token=default_token_generator.make_token(user)
  setup_payload={'uid':uid,'token':token,'password':'A-strong-password-123!'}
  response=self.client.post('/api/v1/auth/staff-password-setup/',setup_payload,format='json')
  self.assertEqual(response.status_code,200,response.data)
  user.refresh_from_db()
  self.assertTrue(user.check_password('A-strong-password-123!'))
  self.assertEqual(self.client.post('/api/v1/auth/staff-password-setup/',setup_payload,format='json').status_code,400)
  invalid=self.client.post('/api/v1/auth/staff-password-setup/',{'uid':'invalid','token':'invalid','password':'A-strong-password-123!'},format='json')
  self.assertEqual(invalid.status_code,400)

 def test_password_setup_rejects_expired_tokens(self):
  self.assertEqual(self.invite(self.admin,{'first_name':'Collector','last_name':'Two','email':'expired@example.com','roles':['COLLECTOR']}).status_code,201)
  user=User.objects.get(email='expired@example.com')
  uid=urlsafe_base64_encode(force_bytes(user.pk))
  token=default_token_generator.make_token(user)
  with override_settings(PASSWORD_RESET_TIMEOUT=-1):
   response=self.client.post('/api/v1/auth/staff-password-setup/',{'uid':uid,'token':token,'password':'A-strong-password-123!'},format='json')
  self.assertEqual(response.status_code,400,response.data)

 def test_customers_and_password_enabled_accounts_cannot_use_password_setup(self):
  customer=User.objects.create_user('setup-customer@example.com','password123',roles=['RESIDENT'])
  customer_uid=urlsafe_base64_encode(force_bytes(customer.pk))
  customer_token=default_token_generator.make_token(customer)
  response=self.client.post('/api/v1/auth/staff-password-setup/',{'uid':customer_uid,'token':customer_token,'password':'A-strong-password-123!'},format='json')
  self.assertEqual(response.status_code,400,response.data)

  existing=User.objects.create_user('setup-existing@example.com','password123',roles=['COLLECTOR'])
  existing_uid=urlsafe_base64_encode(force_bytes(existing.pk))
  existing_token=default_token_generator.make_token(existing)
  response=self.client.post('/api/v1/auth/staff-password-setup/',{'uid':existing_uid,'token':existing_token,'password':'A-strong-password-123!'},format='json')
  self.assertEqual(response.status_code,400,response.data)

 def test_invitation_email_failure_is_visible_without_logging_token(self):
  from .services import send_staff_invitation
  user=User.objects.create_user('email-failure@example.com',None,roles=['COLLECTOR'])
  user.set_unusable_password(); user.save(update_fields=['password'])
  with patch('apps.accounts.services.send_mail', side_effect=OSError('mail unavailable')) as send_mail:
   with self.assertRaises(RuntimeError):
    send_staff_invitation(user,'safe-uid','safe-token')
   send_mail.assert_called_once()
