from django.core.exceptions import ValidationError
from django.test import TestCase
from .models import ServiceArea,Address
from apps.accounts.models import User
class LocationTests(TestCase):
 def test_coordinates_must_be_paired(self):
  user=User.objects.create_user('a@example.com','password123'); address=Address(owner=user,label='Home',address_line='x',city='Nairobi',latitude='1.0')
  with self.assertRaises(ValidationError): address.full_clean()
 def test_service_area_rejects_outside_location(self):
  user=User.objects.create_user('b@example.com','password123'); area=ServiceArea.objects.create(name='Area',min_latitude=0,max_latitude=1,min_longitude=0,max_longitude=1)
  address=Address(owner=user,label='Home',address_line='x',city='Nairobi',latitude=2,longitude=2,service_area=area)
  with self.assertRaises(ValidationError): address.full_clean()
