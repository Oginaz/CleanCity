from django.core.exceptions import ValidationError as DjangoValidationError
from rest_framework import serializers,viewsets
from rest_framework.permissions import IsAuthenticated
from apps.accounts.permissions import StaffOnly
from .models import Address,ServiceArea


def resolve_service_area(city):
    normalized_city=(city or '').strip()
    area=ServiceArea.objects.filter(is_active=True,city__iexact=normalized_city).exclude(city='').order_by('pk').first()
    if not area:
        raise serializers.ValidationError({'non_field_errors':f'CleanCity does not currently provide service in {normalized_city or "this city"}.'})
    return area


class AddressSerializer(serializers.ModelSerializer):
 class Meta: model=Address; fields=['id','label','street_address','city','instructions','owner','created_at']; read_only_fields=['id','owner','created_at']
 def validate(self,attrs):
  street_address=attrs.get('street_address',self.instance.street_address if self.instance else '').strip()
  city_supplied='city' in attrs
  city=attrs.get('city','').strip() if city_supplied else (self.instance.city.strip() if self.instance else '')
  if not street_address: raise serializers.ValidationError({'street_address':'Street address is required.'})
  if not city: raise serializers.ValidationError({'city':'City is required.'})
  if not self.instance or city_supplied:
   resolve_service_area(city)
   attrs['city']=city
  if 'street_address' in attrs: attrs['street_address']=street_address
  return attrs


class AreaSerializer(serializers.ModelSerializer):
 class Meta: model=ServiceArea; fields='__all__'
 def validate(self,attrs):
  instance=self.instance
  candidate=ServiceArea(
   name=attrs.get('name',instance.name if instance else None),
   city=attrs.get('city',instance.city if instance else ''),
   is_active=attrs.get('is_active',instance.is_active if instance else True),
  )
  try:
   candidate.full_clean(validate_unique=False)
  except DjangoValidationError as exc:
   raise serializers.ValidationError(exc.message_dict or {'non_field_errors':exc.messages})
  return attrs
class AddressViewSet(viewsets.ModelViewSet):
 serializer_class=AddressSerializer; permission_classes=[IsAuthenticated]
 def get_queryset(self): return Address.objects.none() if getattr(self.request.user,'is_anonymous',True) else Address.objects.filter(owner=self.request.user)
 def perform_create(self,serializer): serializer.save(owner=self.request.user)
class AreaViewSet(viewsets.ModelViewSet):
 queryset=ServiceArea.objects.all()
 permission_classes=[IsAuthenticated]
 def get_queryset(self):
  user=self.request.user
  if getattr(user,'is_anonymous',True): return ServiceArea.objects.none()
  if user.has_role('ADMIN') or user.has_role('OPS_MANAGER'): return ServiceArea.objects.all().order_by('name','pk')
  return ServiceArea.objects.filter(is_active=True).order_by('name','pk')
 def get_permissions(self):
  if self.action in ('list','retrieve'): return [IsAuthenticated()]
  return [StaffOnly()]
 serializer_class=AreaSerializer
