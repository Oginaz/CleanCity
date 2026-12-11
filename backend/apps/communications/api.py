from django.db import transaction
from django.utils import timezone
from rest_framework import serializers,viewsets
from rest_framework.decorators import action
from rest_framework.response import Response
from rest_framework.permissions import IsAuthenticated
from .models import Notification
class NotificationSerializer(serializers.ModelSerializer):
 class Meta: model=Notification; fields='__all__'; read_only_fields=['id','recipient','request','title','message','read_at','created_at']
class NotificationViewSet(viewsets.ReadOnlyModelViewSet):
 serializer_class=NotificationSerializer; permission_classes=[IsAuthenticated]
 def get_queryset(self): return Notification.objects.none() if getattr(self.request.user,'is_anonymous',True) else Notification.objects.filter(recipient=self.request.user).order_by('-created_at','-pk')
 @action(detail=True,methods=['post'],url_path='read')
 @transaction.atomic
 def mark_read(self,request,pk=None):
  notification=Notification.objects.select_for_update().get(pk=self.get_object().pk)
  if notification.read_at is None:
   notification.read_at=timezone.now(); notification.save(update_fields=['read_at'])
  return Response(self.get_serializer(notification).data)
