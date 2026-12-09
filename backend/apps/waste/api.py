from rest_framework import serializers,viewsets
from rest_framework.permissions import IsAuthenticated
from .models import WasteCategory,Service
class CategorySerializer(serializers.ModelSerializer):
 class Meta: model=WasteCategory; fields='__all__'
class ServiceSerializer(serializers.ModelSerializer):
 class Meta: model=Service; fields='__all__'
class CategoryViewSet(viewsets.ReadOnlyModelViewSet): queryset=WasteCategory.objects.filter(is_active=True); serializer_class=CategorySerializer; permission_classes=[IsAuthenticated]
class ServiceViewSet(viewsets.ReadOnlyModelViewSet): queryset=Service.objects.filter(is_active=True).prefetch_related('categories'); serializer_class=ServiceSerializer; permission_classes=[IsAuthenticated]
