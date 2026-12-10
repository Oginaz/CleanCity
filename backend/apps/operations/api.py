from rest_framework import serializers,viewsets
from django.core.exceptions import ValidationError as DjangoValidationError
from django.db import transaction
from drf_spectacular.utils import extend_schema
from .models import Team,Vehicle,Assignment
from apps.collection_management.models import CollectionRequest
from apps.accounts.permissions import StaffOnly


def validate_team_collectors(collectors):
    errors=[]
    for collector in collectors:
        if not collector.is_active:
            errors.append(f'{collector.email} is inactive and cannot be assigned to a team.')
        elif 'COLLECTOR' not in (collector.roles or []):
            errors.append(f'{collector.email} does not have the COLLECTOR role.')
    if errors:
        raise serializers.ValidationError(errors)


class TeamSerializer(serializers.ModelSerializer):
 class Meta: model=Team; fields='__all__'
 def validate(self,attrs):
  collectors=attrs.get('collectors')
  if collectors is None and self.instance is not None: collectors=self.instance.collectors.all()
  if collectors is not None: validate_team_collectors(collectors)
  return attrs
class VehicleSerializer(serializers.ModelSerializer):
 class Meta: model=Vehicle; fields='__all__'
class AssignmentSerializer(serializers.ModelSerializer):
 class Meta: model=Assignment; fields='__all__'; read_only_fields=['assigned_by']
class StaffViewSet(viewsets.ModelViewSet): permission_classes=[StaffOnly]

class TeamViewSet(StaffViewSet):
    queryset=Team.objects.all(); serializer_class=TeamSerializer

    @transaction.atomic
    def perform_update(self,serializer):
        team=Team.objects.select_for_update().get(pk=serializer.instance.pk)
        requested_collectors=serializer.validated_data.get('collectors')
        collector_ids=set(team.collectors.values_list('pk',flat=True))
        if requested_collectors is not None:
            collector_ids.update(collector.pk for collector in requested_collectors)
        # Assignment creation uses request -> team -> vehicle -> collectors.
        # Team updates use team -> collectors, so membership changes serialize
        # after the team row is locked and before the M2M relation is written.
        list(team.collectors.model.objects.filter(pk__in=sorted(collector_ids)).select_for_update().order_by('pk'))
        candidate_collectors=requested_collectors if requested_collectors is not None else team.collectors.all()
        validate_team_collectors(candidate_collectors)
        serializer.save()

class VehicleViewSet(StaffViewSet): queryset=Vehicle.objects.all(); serializer_class=VehicleSerializer
class AssignmentViewSet(StaffViewSet):
    queryset=Assignment.objects.select_related('request','team','vehicle'); serializer_class=AssignmentSerializer
    @extend_schema(description='Create an assignment for a SCHEDULED collection request. Only ADMIN and OPS_MANAGER users may create assignments. The request is transitioned to ASSIGNED and audited atomically; duplicate or conflicting assignments are rejected.')
    @transaction.atomic
    def perform_create(self,serializer):
        requested_request=serializer.validated_data['request']
        request=CollectionRequest.objects.select_for_update().get(pk=requested_request.pk)
        if hasattr(request, 'assignment'): raise serializers.ValidationError({'request':'Collection request is already assigned.'})
        if request.status != CollectionRequest.Status.SCHEDULED:
            raise serializers.ValidationError({'request':'Collection request must be SCHEDULED before it can be assigned.'})

        team=Team.objects.select_for_update().get(pk=serializer.validated_data['team'].pk)
        vehicle=Vehicle.objects.select_for_update().get(pk=serializer.validated_data['vehicle'].pk)
        collector_ids=list(team.collectors.values_list('pk',flat=True).order_by('pk'))
        # Lock every resource participating in conflict checks before reading assignments.
        list(team.collectors.filter(pk__in=collector_ids).select_for_update().order_by('pk'))

        assignment=Assignment(assigned_by=self.request.user, **serializer.validated_data)
        try:
            assignment.full_clean()
        except DjangoValidationError as exc:
            raise serializers.ValidationError(exc.message_dict)
        assignment.save()
        try:
            request.transition(CollectionRequest.Status.ASSIGNED, self.request.user)
        except ValueError as exc:
            raise serializers.ValidationError({'request':str(exc)})
        serializer.instance=assignment
