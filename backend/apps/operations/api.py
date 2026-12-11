from django.http import Http404
from rest_framework import serializers,viewsets
from rest_framework.permissions import BasePermission
from rest_framework.decorators import action
from rest_framework.response import Response
from django.core.exceptions import ValidationError as DjangoValidationError
from django.db import transaction
from drf_spectacular.utils import extend_schema
from .models import Team,Vehicle,Assignment
from apps.collection_management.models import CollectionRequest
from apps.accounts.models import User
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


class CollectorEndpointPermission(BasePermission):
 def has_permission(self,request,view):
  user=request.user
  return bool(user and user.is_authenticated and user.is_active and 'COLLECTOR' in (user.roles or []))


class CollectorAddressSerializer(serializers.ModelSerializer):
 class Meta: model=CollectionRequest._meta.get_field('address').remote_field.model; fields=['id','label','street_address','city','instructions']


class CollectorServiceSerializer(serializers.ModelSerializer):
 class Meta: model=CollectionRequest._meta.get_field('service').remote_field.model; fields=['id','name','description','pricing_type']


class CollectorCustomerSerializer(serializers.ModelSerializer):
 class Meta: model=CollectionRequest._meta.get_field('customer').remote_field.model; fields=['id','first_name','last_name']


class CollectorRequestSerializer(serializers.ModelSerializer):
 customer=CollectorCustomerSerializer(read_only=True)
 address=CollectorAddressSerializer(read_only=True)
 service=CollectorServiceSerializer(read_only=True)
 class Meta: model=CollectionRequest; fields=['id','status','requested_for','quantity','notes','customer','address','service']


class CollectorTeamSerializer(serializers.ModelSerializer):
 class Meta: model=Team; fields=['id','name']


class CollectorVehicleSerializer(serializers.ModelSerializer):
 class Meta: model=Vehicle; fields=['id','registration_number','capacity']


class CollectorAssignmentSerializer(serializers.ModelSerializer):
 request=CollectorRequestSerializer(read_only=True)
 team=CollectorTeamSerializer(read_only=True)
 vehicle=CollectorVehicleSerializer(read_only=True)
 class Meta: model=Assignment; fields=['id','request','team','vehicle','scheduled_start','scheduled_end','created_at']


class StaffViewSet(viewsets.ModelViewSet): permission_classes=[StaffOnly]

class TeamViewSet(StaffViewSet):
    queryset=Team.objects.all(); serializer_class=TeamSerializer

    @transaction.atomic
    def perform_create(self,serializer):
        requested_collectors=serializer.validated_data.get('collectors',[])
        collector_ids=sorted(collector.pk for collector in requested_collectors)
        locked_collectors=list(User.objects.filter(pk__in=collector_ids).select_for_update().order_by('pk'))
        validate_team_collectors(locked_collectors)
        serializer.validated_data['collectors']=locked_collectors
        serializer.save()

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
        locked_collectors=list(User.objects.filter(pk__in=sorted(collector_ids)).select_for_update().order_by('pk'))
        locked_by_id={collector.pk:collector for collector in locked_collectors}
        candidate_collectors=locked_collectors if requested_collectors is None else [locked_by_id[collector.pk] for collector in requested_collectors]
        validate_team_collectors(candidate_collectors)
        if requested_collectors is not None:
            serializer.validated_data['collectors']=candidate_collectors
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


class CollectorAssignmentViewSet(viewsets.ReadOnlyModelViewSet):
    permission_classes=[CollectorEndpointPermission]
    serializer_class=CollectorAssignmentSerializer

    def get_queryset(self):
        if not self.request.user.is_authenticated:
            return Assignment.objects.none()
        return Assignment.objects.filter(team__collectors=self.request.user).select_related(
            'request__customer','request__address','request__service','team','vehicle'
        ).order_by('scheduled_start','pk').distinct()

    def _locked_assignment(self,pk):
        # Lock the assignment through its base table. The collector queryset
        # joins the team membership M2M and uses DISTINCT, which PostgreSQL
        # rejects when combined with FOR UPDATE.
        try:
            assignment=Assignment.objects.select_for_update().get(pk=pk)
        except Assignment.DoesNotExist:
            raise Http404
        request=CollectionRequest.objects.select_for_update().get(pk=assignment.request_id)
        team=Team.objects.select_for_update().get(pk=assignment.team_id)
        if not team.collectors.filter(pk=self.request.user.pk).exists():
            raise Http404
        assignment.request=request
        assignment.team=team
        return assignment,request

    @extend_schema(description='Start a collection assigned to one of the authenticated collector\'s teams.')
    @action(detail=True,methods=['post'],url_path='start')
    @transaction.atomic
    def start(self,request,pk=None):
        assignment,collection_request=self._locked_assignment(pk)
        try:
            collection_request.transition(CollectionRequest.Status.IN_PROGRESS,request.user)
        except ValueError as exc:
            raise serializers.ValidationError({'detail':str(exc)})
        return Response(self.get_serializer(assignment).data)

    @extend_schema(description='Complete an in-progress collection assigned to one of the authenticated collector\'s teams.')
    @action(detail=True,methods=['post'],url_path='complete')
    @transaction.atomic
    def complete(self,request,pk=None):
        assignment,collection_request=self._locked_assignment(pk)
        try:
            collection_request.transition(CollectionRequest.Status.COMPLETED,request.user)
        except ValueError as exc:
            raise serializers.ValidationError({'detail':str(exc)})
        return Response(self.get_serializer(assignment).data)
