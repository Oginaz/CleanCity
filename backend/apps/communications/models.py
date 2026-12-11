from django.conf import settings
from django.db import models
class Notification(models.Model): recipient=models.ForeignKey(settings.AUTH_USER_MODEL,on_delete=models.CASCADE,related_name='notifications'); request=models.ForeignKey('collection_management.CollectionRequest',on_delete=models.CASCADE,related_name='notifications',null=True,blank=True); title=models.CharField(max_length=200); message=models.TextField(); read_at=models.DateTimeField(null=True,blank=True); created_at=models.DateTimeField(auto_now_add=True)
