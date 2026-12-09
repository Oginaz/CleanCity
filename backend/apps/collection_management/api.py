from rest_framework import serializers,viewsets
from rest_framework.decorators import action
from rest_framework.response import Response
from rest_framework.permissions import IsAuthenticated
from apps.accounts.permissions import StaffOnly
from .models import CollectionRequest,StatusHistory
class RequestSerializer(serializers.ModelSerializer):
 class Meta: model=CollectionRequest; fields='__all__'; read_only_fields=['customer','status']
 def validate_address(self,value):
  if value.owner_id != self.context['request'].user.id: raise serializers.ValidationError('You do not own this address.')
  return value
class RequestViewSet(viewsets.ModelViewSet):
 serializer_class=RequestSerializer; permission_classes=[IsAuthenticated]
 def get_queryset(self):
  queryset=CollectionRequest.objects.select_related('address','service')
  if getattr(self.request.user,'is_anonymous',True): return queryset.none()
  return queryset if self.request.user.is_superuser or self.request.user.has_role('OPS_MANAGER') or self.request.user.has_role('ADMIN') else queryset.filter(customer=self.request.user)
 def perform_create(self,serializer): serializer.save(customer=self.request.user)
 @action(detail=True,methods=['post'],permission_classes=[StaffOnly],url_path='transition')
 def transition(self,request,pk=None):
  obj=self.get_object(); new_status=request.data.get('status')
  try: obj.transition(new_status,request.user)
  except ValueError as exc: return Response({'detail':str(exc)},status=400)
  return Response(self.get_serializer(obj).data)
class HistorySerializer(serializers.ModelSerializer):
 class Meta: model=StatusHistory; fields='__all__'
