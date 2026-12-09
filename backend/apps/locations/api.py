from rest_framework import serializers,viewsets
from rest_framework.permissions import IsAuthenticated
from .models import Address,ServiceArea
class AddressSerializer(serializers.ModelSerializer):
 class Meta: model=Address; fields='__all__'; read_only_fields=['owner']
class AreaSerializer(serializers.ModelSerializer):
 class Meta: model=ServiceArea; fields='__all__'
class AddressViewSet(viewsets.ModelViewSet):
 serializer_class=AddressSerializer; permission_classes=[IsAuthenticated]
 def get_queryset(self): return Address.objects.none() if getattr(self.request.user,'is_anonymous',True) else Address.objects.filter(owner=self.request.user).select_related('service_area')
 def perform_create(self,serializer): serializer.save(owner=self.request.user)
class AreaViewSet(viewsets.ModelViewSet): queryset=ServiceArea.objects.filter(is_active=True); serializer_class=AreaSerializer; permission_classes=[IsAuthenticated]
