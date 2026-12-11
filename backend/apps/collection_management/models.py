from django.conf import settings
from django.db import models
from django.db import transaction
from django.utils import timezone
from apps.locations.models import Address
from apps.waste.models import Service

class CollectionRequest(models.Model):
    class Status(models.TextChoices): PENDING='PENDING'; APPROVED='APPROVED'; SCHEDULED='SCHEDULED'; ASSIGNED='ASSIGNED'; IN_PROGRESS='IN_PROGRESS'; COMPLETED='COMPLETED'; REJECTED='REJECTED'; CANCELLED='CANCELLED'; FAILED='FAILED'
    customer=models.ForeignKey(settings.AUTH_USER_MODEL, on_delete=models.PROTECT, related_name='collection_requests'); address=models.ForeignKey(Address, on_delete=models.PROTECT, related_name='collection_requests'); service=models.ForeignKey(Service, on_delete=models.PROTECT, related_name='collection_requests'); requested_for=models.DateTimeField(); quantity=models.DecimalField(max_digits=10, decimal_places=3, null=True, blank=True); status=models.CharField(max_length=20, choices=Status.choices, default=Status.PENDING); notes=models.TextField(blank=True); created_at=models.DateTimeField(auto_now_add=True); updated_at=models.DateTimeField(auto_now=True)
    def transition(self, new_status, actor):
        allowed={self.Status.PENDING:{self.Status.APPROVED,self.Status.REJECTED,self.Status.CANCELLED},self.Status.APPROVED:{self.Status.SCHEDULED,self.Status.CANCELLED},self.Status.SCHEDULED:{self.Status.ASSIGNED,self.Status.CANCELLED},self.Status.ASSIGNED:{self.Status.IN_PROGRESS,self.Status.CANCELLED},self.Status.IN_PROGRESS:{self.Status.COMPLETED,self.Status.FAILED}}
        if new_status not in allowed.get(self.status,set()): raise ValueError(f'Cannot transition from {self.status} to {new_status}.')
        with transaction.atomic():
            old=self.status; self.status=new_status; self.save(update_fields=['status','updated_at']); StatusHistory.objects.create(request=self, from_status=old, to_status=new_status, actor=actor)
            from apps.communications.services import notify_request_status
            notify_request_status(self, new_status)
class StatusHistory(models.Model):
    request=models.ForeignKey(CollectionRequest,on_delete=models.CASCADE,related_name='status_history'); from_status=models.CharField(max_length=20); to_status=models.CharField(max_length=20); actor=models.ForeignKey(settings.AUTH_USER_MODEL,on_delete=models.PROTECT); created_at=models.DateTimeField(default=timezone.now)
