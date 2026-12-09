from django.db import models
from apps.collection_management.models import CollectionRequest
from apps.waste.models import WasteCategory
class RecoveryRecord(models.Model): collection_request=models.ForeignKey(CollectionRequest,on_delete=models.PROTECT); category=models.ForeignKey(WasteCategory,on_delete=models.PROTECT); quantity=models.DecimalField(max_digits=10,decimal_places=3); recorded_by=models.ForeignKey('accounts.User',on_delete=models.PROTECT); recorded_at=models.DateTimeField(auto_now_add=True)
