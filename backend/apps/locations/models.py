from django.conf import settings
from django.core.exceptions import ValidationError
from django.db import models

class ServiceArea(models.Model):
    name=models.CharField(max_length=120, unique=True); city=models.CharField(max_length=120, blank=True, default=''); is_active=models.BooleanField(default=True)
    def clean(self):
        if not (self.city or '').strip(): raise ValidationError({'city':'A service area city is required.'})

class Address(models.Model):
    owner=models.ForeignKey(settings.AUTH_USER_MODEL, on_delete=models.CASCADE, related_name='addresses'); label=models.CharField(max_length=120); street_address=models.TextField(); city=models.CharField(max_length=120); instructions=models.TextField(blank=True); created_at=models.DateTimeField(auto_now_add=True)
