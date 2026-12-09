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
