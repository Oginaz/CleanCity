from django.conf import settings
from django.db import models
from apps.collection_management.models import CollectionRequest
class Complaint(models.Model):
    class Status(models.TextChoices): OPEN='OPEN'; IN_REVIEW='IN_REVIEW'; RESOLVED='RESOLVED'; CLOSED='CLOSED'
    customer=models.ForeignKey(settings.AUTH_USER_MODEL,on_delete=models.PROTECT,related_name='complaints'); request=models.ForeignKey(CollectionRequest,on_delete=models.SET_NULL,null=True,blank=True); subject=models.CharField(max_length=200); description=models.TextField(); status=models.CharField(max_length=20,choices=Status.choices,default=Status.OPEN); resolution=models.TextField(blank=True); created_at=models.DateTimeField(auto_now_add=True)
