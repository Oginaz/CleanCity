from django.db import connection
from rest_framework import mixins, serializers, viewsets

from apps.accounts.permissions import StaffOnly
from .models import User


class CollectorSerializer(serializers.ModelSerializer):
    password=serializers.CharField(write_only=True,required=False,min_length=8)
    has_team=serializers.SerializerMethodField()
    team_names=serializers.SerializerMethodField()

    class Meta:
        model=User
        fields=['id','email','first_name','last_name','phone','is_active','roles','password','has_team','team_names','date_joined']
        read_only_fields=['id','roles','has_team','team_names','date_joined']

    def validate(self,attrs):
        if self.instance is None and not attrs.get('password'):
            raise serializers.ValidationError({'password':'A password is required when creating a collector account.'})
        return attrs

    def create(self,validated_data):
        password=validated_data.pop('password')
        validated_data.pop('roles',None)
        return User.objects.create_user(password=password,roles=[User.Role.COLLECTOR],**validated_data)

    def update(self,instance,validated_data):
        validated_data.pop('roles',None)
        password=validated_data.pop('password',None)
        for attr,value in validated_data.items(): setattr(instance,attr,value)
        if password: instance.set_password(password)
        instance.save()
        return instance

    def get_has_team(self,obj)->bool: return obj.teams.exists()
    def get_team_names(self,obj)->list[str]: return list(obj.teams.values_list('name',flat=True))


class CollectorViewSet(mixins.ListModelMixin,mixins.RetrieveModelMixin,mixins.CreateModelMixin,mixins.UpdateModelMixin,viewsets.GenericViewSet):
    permission_classes=[StaffOnly]
    serializer_class=CollectorSerializer
    search_fields=['email','first_name','last_name','phone']
    ordering_fields=['email','first_name','last_name','date_joined','is_active']
    ordering=['email']

    def get_queryset(self):
        # JSONField contains is unavailable on SQLite, which is supported for tests.
        lookup={'roles__icontains':'"COLLECTOR"'} if connection.vendor=='sqlite' else {'roles__contains':['COLLECTOR']}
        return User.objects.filter(**lookup)
