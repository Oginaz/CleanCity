from rest_framework import serializers,viewsets
from rest_framework.permissions import IsAuthenticated
from .models import Complaint
class ComplaintSerializer(serializers.ModelSerializer):
 class Meta: model=Complaint; fields='__all__'; read_only_fields=['customer','status']
class ComplaintViewSet(viewsets.ModelViewSet):
 serializer_class=ComplaintSerializer; permission_classes=[IsAuthenticated]
 def get_queryset(self): return Complaint.objects.none() if getattr(self.request.user,'is_anonymous',True) else Complaint.objects.filter(customer=self.request.user)
 def perform_create(self,serializer): serializer.save(customer=self.request.user)
