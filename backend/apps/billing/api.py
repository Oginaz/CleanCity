from rest_framework import serializers,viewsets
from rest_framework.permissions import IsAuthenticated
from .models import Invoice,Payment
class InvoiceSerializer(serializers.ModelSerializer):
 class Meta: model=Invoice; fields='__all__'
class PaymentSerializer(serializers.ModelSerializer):
 class Meta: model=Payment; fields='__all__'; read_only_fields=['status','confirmed_at']
class InvoiceViewSet(viewsets.ReadOnlyModelViewSet):
 serializer_class=InvoiceSerializer; permission_classes=[IsAuthenticated]
 def get_queryset(self): return Invoice.objects.none() if getattr(self.request.user,'is_anonymous',True) else Invoice.objects.filter(customer=self.request.user).prefetch_related('lines','payments')
class PaymentViewSet(viewsets.ModelViewSet):
 serializer_class=PaymentSerializer; permission_classes=[IsAuthenticated]
 def get_queryset(self): return Payment.objects.none() if getattr(self.request.user,'is_anonymous',True) else Payment.objects.filter(invoice__customer=self.request.user).select_related('invoice')
 def perform_create(self,serializer):
  invoice=serializer.validated_data['invoice']
  if invoice.customer_id != self.request.user.id: raise serializers.ValidationError('You do not own this invoice.')
  serializer.save()
