from django.test import TestCase
from apps.accounts.models import User
from apps.locations.models import Address
from apps.waste.models import Service
from .models import CollectionRequest
class LifecycleTests(TestCase):
 def setUp(self):
  self.user=User.objects.create_user('c@example.com','password123'); self.address=Address.objects.create(owner=self.user,label='Home',address_line='x',city='Nairobi'); self.service=Service.objects.create(name='Basic',pricing_type='FIXED'); self.request=CollectionRequest.objects.create(customer=self.user,address=self.address,service=self.service,requested_for='2030-01-01T10:00:00Z')
 def test_invalid_transition_is_rejected(self):
  with self.assertRaises(ValueError): self.request.transition('COMPLETED',self.user)
 def test_valid_transition_is_audited(self):
  self.request.transition('APPROVED',self.user); self.assertEqual(self.request.status,'APPROVED'); self.assertEqual(self.request.status_history.count(),1)
