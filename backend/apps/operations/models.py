from django.conf import settings
from django.core.exceptions import ValidationError
from django.db import models
from django.db.models import Q
from apps.collection_management.models import CollectionRequest


class Team(models.Model):
    name=models.CharField(max_length=120); collectors=models.ManyToManyField(settings.AUTH_USER_MODEL, related_name='teams'); is_active=models.BooleanField(default=True)


class Vehicle(models.Model):
    registration_number=models.CharField(max_length=40,unique=True); capacity=models.DecimalField(max_digits=10,decimal_places=2); is_active=models.BooleanField(default=True)


class Assignment(models.Model):
    request=models.OneToOneField(CollectionRequest,on_delete=models.CASCADE,related_name='assignment'); team=models.ForeignKey(Team,on_delete=models.PROTECT,related_name='assignments'); vehicle=models.ForeignKey(Vehicle,on_delete=models.PROTECT,related_name='assignments'); scheduled_start=models.DateTimeField(); scheduled_end=models.DateTimeField(); assigned_by=models.ForeignKey(settings.AUTH_USER_MODEL,on_delete=models.PROTECT,related_name='made_assignments'); created_at=models.DateTimeField(auto_now_add=True)
    class Meta: constraints=[models.UniqueConstraint(fields=['vehicle','scheduled_start'],name='unique_vehicle_start')]
    def clean(self):
        errors={}
        if self.scheduled_end <= self.scheduled_start: errors['scheduled_end']='Assignment end must be after start.'
        if self.team_id and not self.team.is_active: errors['team']='Team is inactive.'
        if self.vehicle_id and not self.vehicle.is_active: errors['vehicle']='Vehicle is inactive.'
        if self.team_id:
            members=self.team.collectors.all()
            if not members.exists(): errors['team']='Team must have at least one collector.'
            elif members.filter(is_active=False).exists() or any(not member.has_role('COLLECTOR') for member in members):
                errors['team']='All team members must be active collectors.'
        if self.vehicle_id and self.scheduled_start and self.scheduled_end and self.scheduled_end > self.scheduled_start:
            conflict=Assignment.objects.filter(vehicle=self.vehicle,scheduled_start__lt=self.scheduled_end,scheduled_end__gt=self.scheduled_start).exclude(pk=self.pk)
            if conflict.exists(): errors['vehicle']='Vehicle is already assigned during this period.'
        if self.team_id and self.scheduled_start and self.scheduled_end and self.scheduled_end > self.scheduled_start:
            conflict=Assignment.objects.filter(team__collectors__in=self.team.collectors.all(),scheduled_start__lt=self.scheduled_end,scheduled_end__gt=self.scheduled_start).exclude(pk=self.pk).distinct()
            if conflict.exists(): errors['team']='A collector in this team is already assigned during this period.'
        if errors: raise ValidationError(errors)
