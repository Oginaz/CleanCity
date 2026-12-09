from rest_framework import serializers,viewsets
from rest_framework.permissions import IsAuthenticated
from django.db import transaction
from .models import Team,Vehicle,Assignment
from apps.accounts.permissions import StaffOnly
class TeamSerializer(serializers.ModelSerializer):
 class Meta: model=Team; fields='__all__'
class VehicleSerializer(serializers.ModelSerializer):
 class Meta: model=Vehicle; fields='__all__'
class AssignmentSerializer(serializers.ModelSerializer):
 class Meta: model=Assignment; fields='__all__'; read_only_fields=['assigned_by']
class StaffViewSet(viewsets.ModelViewSet): permission_classes=[StaffOnly]
class TeamViewSet(StaffViewSet): queryset=Team.objects.all(); serializer_class=TeamSerializer
class VehicleViewSet(StaffViewSet): queryset=Vehicle.objects.all(); serializer_class=VehicleSerializer
class AssignmentViewSet(StaffViewSet):
    queryset=Assignment.objects.select_related('request','team','vehicle'); serializer_class=AssignmentSerializer
    @transaction.atomic
    def perform_create(self,serializer):
        request = serializer.validated_data['request'].__class__.objects.select_for_update().get(pk=serializer.validated_data['request'].pk)
        if hasattr(request, 'assignment'): raise serializers.ValidationError('Collection request is already assigned.')
        assignment=serializer.save(assigned_by=self.request.user); assignment.full_clean()
