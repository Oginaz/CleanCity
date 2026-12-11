from django.test import TestCase
from .models import User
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

 def test_admin_and_manager_can_create_independent_collectors(self):
  response=self.request('post','/api/v1/collectors/',self.admin,self.collector_payload)
  self.assertEqual(response.status_code,201,response.data)
  collector=User.objects.get(email='new-collector@example.com')
  self.assertEqual(collector.roles,['COLLECTOR'])
  self.assertFalse(collector.teams.exists())
  self.assertTrue(collector.check_password(self.collector_payload['password']))
  manager_payload={**self.collector_payload,'email':'manager-collector@example.com','roles':['ADMIN'],'is_superuser':True}
  response=self.request('post','/api/v1/collectors/',self.manager,manager_payload)
  self.assertEqual(response.status_code,201,response.data)
  self.assertEqual(User.objects.get(email='manager-collector@example.com').roles,['COLLECTOR'])
  self.assertFalse(User.objects.get(email='manager-collector@example.com').is_superuser)

 def test_staff_can_search_and_activate_or_deactivate_collectors(self):
  collector=User.objects.create_user('managed-collector@example.com','password123',roles=['COLLECTOR'])
  response=self.request('get','/api/v1/collectors/?search=managed-collector',self.manager)
  self.assertEqual(response.status_code,200)
  self.assertEqual(response.data['results'][0]['id'],collector.pk)
  response=self.request('patch',f'/api/v1/collectors/{collector.pk}/',self.admin,{'is_active':False})
  self.assertEqual(response.status_code,200,response.data)
  self.assertFalse(response.data['is_active'])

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
