from django.conf import settings
from django.core.exceptions import ValidationError
from django.db import models

class ServiceArea(models.Model):
    name=models.CharField(max_length=120, unique=True); min_latitude=models.DecimalField(max_digits=9, decimal_places=6); max_latitude=models.DecimalField(max_digits=9, decimal_places=6); min_longitude=models.DecimalField(max_digits=9, decimal_places=6); max_longitude=models.DecimalField(max_digits=9, decimal_places=6); is_active=models.BooleanField(default=True)
    def contains(self, latitude, longitude): return self.is_active and self.min_latitude <= latitude <= self.max_latitude and self.min_longitude <= longitude <= self.max_longitude
    def clean(self):
        if self.min_latitude >= self.max_latitude or self.min_longitude >= self.max_longitude: raise ValidationError('Service area bounds are invalid.')

class Address(models.Model):
    owner=models.ForeignKey(settings.AUTH_USER_MODEL, on_delete=models.CASCADE, related_name='addresses'); label=models.CharField(max_length=120); address_line=models.TextField(); city=models.CharField(max_length=120); latitude=models.DecimalField(max_digits=9, decimal_places=6, null=True, blank=True); longitude=models.DecimalField(max_digits=9, decimal_places=6, null=True, blank=True); instructions=models.TextField(blank=True); service_area=models.ForeignKey(ServiceArea, null=True, blank=True, on_delete=models.SET_NULL, related_name='addresses'); created_at=models.DateTimeField(auto_now_add=True)
    def clean(self):
        if (self.latitude is None) != (self.longitude is None): raise ValidationError('Latitude and longitude must be supplied together.')
        if self.latitude is not None and self.service_area and not self.service_area.contains(self.latitude, self.longitude): raise ValidationError('Location is outside the service area.')
