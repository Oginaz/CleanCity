from django.conf import settings
from django.db import models
from django.db.models import Q
from apps.collection_management.models import CollectionRequest
class Team(models.Model): name=models.CharField(max_length=120); collectors=models.ManyToManyField(settings.AUTH_USER_MODEL, related_name='teams'); is_active=models.BooleanField(default=True)
class Vehicle(models.Model): registration_number=models.CharField(max_length=40,unique=True); capacity=models.DecimalField(max_digits=10,decimal_places=2); is_active=models.BooleanField(default=True)
class Assignment(models.Model):
    request=models.OneToOneField(CollectionRequest,on_delete=models.CASCADE,related_name='assignment'); team=models.ForeignKey(Team,on_delete=models.PROTECT,related_name='assignments'); vehicle=models.ForeignKey(Vehicle,on_delete=models.PROTECT,related_name='assignments'); scheduled_start=models.DateTimeField(); scheduled_end=models.DateTimeField(); assigned_by=models.ForeignKey(settings.AUTH_USER_MODEL,on_delete=models.PROTECT,related_name='made_assignments'); created_at=models.DateTimeField(auto_now_add=True)
    class Meta: constraints=[models.UniqueConstraint(fields=['vehicle','scheduled_start'],name='unique_vehicle_start')]
    def clean(self):
        if self.scheduled_end <= self.scheduled_start: raise ValueError('Assignment end must be after start.')
        conflict=Assignment.objects.filter(vehicle=self.vehicle,scheduled_start__lt=self.scheduled_end,scheduled_end__gt=self.scheduled_start).exclude(pk=self.pk)
        if conflict.exists(): raise ValueError('Vehicle is already assigned during this period.')
