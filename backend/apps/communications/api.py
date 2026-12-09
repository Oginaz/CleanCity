from rest_framework import serializers,viewsets
from rest_framework.permissions import IsAuthenticated
from .models import Notification
class NotificationSerializer(serializers.ModelSerializer):
 class Meta: model=Notification; fields='__all__'; read_only_fields=['recipient']
class NotificationViewSet(viewsets.ReadOnlyModelViewSet):
 serializer_class=NotificationSerializer; permission_classes=[IsAuthenticated]
 def get_queryset(self): return Notification.objects.none() if getattr(self.request.user,'is_anonymous',True) else Notification.objects.filter(recipient=self.request.user)
