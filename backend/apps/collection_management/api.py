from rest_framework import mixins,serializers,viewsets
from rest_framework.decorators import action
from rest_framework.response import Response
from rest_framework.permissions import BasePermission,IsAuthenticated
from rest_framework.exceptions import PermissionDenied
from django.utils import timezone
from django.db import transaction
from django.db.models import Prefetch
from django.shortcuts import get_object_or_404
from apps.accounts.permissions import StaffOnly
from apps.locations.api import resolve_service_area
from .models import CollectionRequest,StatusHistory


class CustomerRequestCreatePermission(BasePermission):
 def has_permission(self,request,view):
  user=request.user
  roles=set(user.roles or []) if user else set()
  return bool(user and user.is_authenticated and user.is_active and not user.is_superuser and not roles.intersection({'COLLECTOR','ADMIN','OPS_MANAGER'}) and roles.intersection({'RESIDENT','BUSINESS'}))


class StatusHistoryActorSerializer(serializers.ModelSerializer):
 class Meta: model=CollectionRequest._meta.get_field('customer').remote_field.model; fields=['id','first_name','last_name']; read_only_fields=['id','first_name','last_name']
class StatusHistorySerializer(serializers.ModelSerializer):
 actor=StatusHistoryActorSerializer(read_only=True)
 actor_name=serializers.SerializerMethodField()
 class Meta: model=StatusHistory; fields=['id','from_status','to_status','created_at','actor','actor_name']; read_only_fields=['id','from_status','to_status','created_at','actor','actor_name']
 def get_actor_name(self,obj):
  name=' '.join(filter(None,[obj.actor.first_name,obj.actor.last_name]))
  return name or 'CleanCity team'
class RequestSerializer(serializers.ModelSerializer):
 status_history=StatusHistorySerializer(many=True,read_only=True)
 class Meta: model=CollectionRequest; fields=['id','customer','address','service','requested_for','quantity','status','notes','created_at','updated_at','status_history']; read_only_fields=['customer','status','created_at','updated_at','status_history']
 def validate_address(self,value):
  expected_owner=self.instance.customer_id if self.instance is not None else self.context['request'].user.id
  if value.owner_id != expected_owner: raise serializers.ValidationError('The address does not belong to this collection request customer.')
  if not value.street_address.strip(): raise serializers.ValidationError('The selected address must include a street address.')
  if not value.city.strip(): raise serializers.ValidationError('The selected address must include a city.')
  resolve_service_area(value.city)
  return value
 def validate_service(self,value):
  if not value.is_active: raise serializers.ValidationError('The selected collection service is inactive.')
  return value
 def validate_requested_for(self,value):
  if value<=timezone.now(): raise serializers.ValidationError('Requested collection time must be in the future.')
  return value
 def validate(self,attrs):
  service=attrs.get('service',self.instance.service if self.instance else None)
  quantity=attrs.get('quantity',self.instance.quantity if self.instance else None)
  if service and service.pricing_type == service.Pricing.QUANTITY and quantity is None:
   raise serializers.ValidationError({'quantity':'Quantity is required for this service.'})
  if quantity is not None and quantity <= 0:
   raise serializers.ValidationError({'quantity':'Quantity must be greater than zero.'})
  return attrs
class RequestViewSet(mixins.ListModelMixin,mixins.RetrieveModelMixin,mixins.CreateModelMixin,mixins.UpdateModelMixin,viewsets.GenericViewSet):
 serializer_class=RequestSerializer; permission_classes=[IsAuthenticated]
 def get_permissions(self):
  if self.action=='transition': return [StaffOnly()]
  if self.action=='create': return [CustomerRequestCreatePermission()]
  return [IsAuthenticated()]
 def get_queryset(self):
  history=StatusHistory.objects.select_related('actor').order_by('created_at','pk')
  queryset=CollectionRequest.objects.select_related('address','service').prefetch_related(Prefetch('status_history',queryset=history)).order_by('-created_at','-pk')
  if getattr(self.request.user,'is_anonymous',True): return queryset.none()
  return queryset if self.request.user.is_superuser or self.request.user.has_role('OPS_MANAGER') or self.request.user.has_role('ADMIN') else queryset.filter(customer=self.request.user)
 @transaction.atomic
 def perform_create(self,serializer):
  request=serializer.save(customer=self.request.user)
  from apps.communications.services import notify_request_submitted
  notify_request_submitted(request)
 def perform_update(self,serializer):
  user=self.request.user
  is_staff=user.is_superuser or user.has_role('ADMIN') or user.has_role('OPS_MANAGER')
  if not is_staff:
   if user.pk != serializer.instance.customer_id: raise PermissionDenied('You may only update your own collection requests.')
   if serializer.instance.status != CollectionRequest.Status.PENDING: raise PermissionDenied('Only PENDING collection requests may be updated by customers.')
  serializer.save()
 @action(detail=True,methods=['post'],permission_classes=[StaffOnly],url_path='transition')
 @transaction.atomic
 def transition(self,request,pk=None):
  obj=get_object_or_404(self.get_queryset().select_for_update(),pk=pk); new_status=request.data.get('status')
  try: obj.transition(new_status,request.user)
  except ValueError as exc: return Response({'detail':str(exc)},status=400)
  obj._prefetched_objects_cache.pop('status_history',None)
  return Response(self.get_serializer(obj).data)
class HistorySerializer(serializers.ModelSerializer):
 class Meta: model=StatusHistory; fields='__all__'
