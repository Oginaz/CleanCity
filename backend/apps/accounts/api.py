from django.db import connection, transaction
from django.db.models import Q
from rest_framework import mixins, serializers, viewsets

from apps.accounts.permissions import AdminOnly, StaffOnly
from apps.collection_management.models import CollectionRequest
from apps.operations.models import Assignment, Team
from .models import StaffRoleAuditLog, User
from .serializers import CUSTOMER_ROLES, STAFF_ROLES
from .services import invalidate_user_authentication


class StrictBooleanField(serializers.BooleanField):
    def to_internal_value(self,data):
        if not isinstance(data,bool):
            self.fail('invalid', input=data)
        return data


class AdminUserSerializer(serializers.ModelSerializer):
    roles=serializers.ListField(
        child=serializers.ChoiceField(choices=User.Role.choices),
        required=False,
    )
    is_active=StrictBooleanField(required=False)
    reason=serializers.CharField(write_only=True,required=False,allow_blank=True)

    class Meta:
        model=User
        fields=['id','email','first_name','last_name','phone','roles','is_active','reason','date_joined']
        read_only_fields=['id','email','first_name','last_name','phone','date_joined']

    def to_internal_value(self,data):
        writable_fields={'roles','is_active','reason'}
        unsupported=set(data) - writable_fields
        if unsupported:
            raise serializers.ValidationError({
                field:'This field cannot be modified through the user-management endpoint.'
                for field in sorted(unsupported)
            })
        return super().to_internal_value(data)

    def validate_roles(self,value):
        if len(value) != len(set(value)):
            raise serializers.ValidationError('Roles must not contain duplicates.')
        return value

    def validate(self,attrs):
        if self.instance is not None and self.instance.is_superuser:
            raise serializers.ValidationError('Superuser accounts cannot be modified through this endpoint.')
        if self.instance is not None and 'roles' in attrs:
            current_roles=set(self.instance.roles or [])
            requested_roles=set(attrs['roles'])
            actor=self.context['request'].user
            if ('ADMIN' in current_roles) != ('ADMIN' in requested_roles):
                if not actor.is_active or 'ADMIN' not in (actor.roles or []):
                    raise serializers.ValidationError({'roles':'Only an active administrator can assign or remove the ADMIN role.'})
            if current_roles & CUSTOMER_ROLES:
                if requested_roles != current_roles:
                    raise serializers.ValidationError({'roles':'Customer roles cannot be changed through the generic user endpoint.'})
            elif current_roles & STAFF_ROLES:
                if requested_roles & CUSTOMER_ROLES:
                    raise serializers.ValidationError({'roles':'Staff accounts cannot be converted into customer accounts.'})
            elif requested_roles:
                raise serializers.ValidationError({'roles':'Roleless accounts cannot be assigned roles through the generic user endpoint.'})
        return attrs


class CollectorSerializer(serializers.ModelSerializer):
    has_team=serializers.SerializerMethodField()
    team_names=serializers.SerializerMethodField()

    class Meta:
        model=User
        fields=['id','email','first_name','last_name','phone','is_active','roles','has_team','team_names','date_joined']
        read_only_fields=['id','roles','has_team','team_names','date_joined']

    def to_internal_value(self, data):
        if 'password' in data:
            raise serializers.ValidationError({'password':'Password changes are not supported through collector management. Use the staff password setup invitation.'})
        return super().to_internal_value(data)

    def update(self,instance,validated_data):
        validated_data.pop('roles',None)
        for attr,value in validated_data.items(): setattr(instance,attr,value)
        instance.save()
        return instance

    def get_has_team(self,obj)->bool: return obj.teams.exists()
    def get_team_names(self,obj)->list[str]: return list(obj.teams.values_list('name',flat=True))


class CollectorViewSet(mixins.ListModelMixin,mixins.RetrieveModelMixin,mixins.UpdateModelMixin,viewsets.GenericViewSet):
    permission_classes=[StaffOnly]
    serializer_class=CollectorSerializer
    search_fields=['email','first_name','last_name','phone']
    ordering_fields=['email','first_name','last_name','date_joined','is_active']
    ordering=['email']

    def get_queryset(self):
        # JSONField contains is unavailable on SQLite, which is supported for tests.
        lookup={'roles__icontains':'"COLLECTOR"'} if connection.vendor=='sqlite' else {'roles__contains':['COLLECTOR']}
        return User.objects.filter(**lookup)

    @transaction.atomic
    def perform_update(self, serializer):
        target = User.objects.select_for_update().get(pk=serializer.instance.pk)
        was_active = target.is_active
        serializer.instance = target
        serializer.save()
        if was_active and not target.is_active:
            invalidate_user_authentication(target)


class UserManagementViewSet(mixins.ListModelMixin,mixins.RetrieveModelMixin,mixins.UpdateModelMixin,viewsets.GenericViewSet):
    permission_classes=[AdminOnly]
    serializer_class=AdminUserSerializer
    filterset_fields=['is_active']
    search_fields=['email','first_name','last_name','phone']
    ordering_fields=['email','first_name','last_name','date_joined','is_active']
    ordering=['email','pk']

    def get_queryset(self):
        queryset=User.objects.all().order_by(*self.ordering)
        role=self.request.query_params.get('role')
        if role:
            valid_roles={choice[0] for choice in User.Role.choices}
            if role not in valid_roles:
                return queryset.none()
            lookup={'roles__icontains':f'"{role}"'} if connection.vendor=='sqlite' else {'roles__contains':[role]}
            queryset=queryset.filter(**lookup)
        return queryset

    def _active_administrators(self):
        admin_query=Q(roles__icontains='"ADMIN"') if connection.vendor=='sqlite' else Q(roles__contains=['ADMIN'])
        return User.objects.filter(is_active=True).filter(admin_query).order_by('pk')

    @transaction.atomic
    def perform_update(self,serializer):
        requested_roles=serializer.validated_data.get('roles')
        target_id=serializer.instance.pk
        removing_collector_candidate=requested_roles is not None and 'COLLECTOR' in (serializer.instance.roles or []) and 'COLLECTOR' not in requested_roles
        if removing_collector_candidate:
            # Team creation, team updates and assignment execution all serialize
            # collector membership through Team rows. Lock every existing team
            # before reading this collector's memberships, in stable order.
            list(Team.objects.select_for_update().order_by('pk'))
        # Lock active administrators in a stable order before evaluating the result.
        # For collector removal this follows the Team lock to match operations.
        active_administrators=list(self._active_administrators().select_for_update())
        target=User.objects.select_for_update().get(pk=target_id)
        if target.is_superuser:
            raise serializers.ValidationError('Superuser accounts cannot be modified through this endpoint.')

        previous_roles=list(target.roles or [])
        was_active=target.is_active
        reason=serializer.validated_data.pop('reason','')
        resulting_roles=serializer.validated_data.get('roles',target.roles or [])
        resulting_active=serializer.validated_data.get('is_active',target.is_active)
        currently_administrator=target.is_active and ('ADMIN' in (target.roles or []))
        remains_administrator=resulting_active and 'ADMIN' in resulting_roles
        if currently_administrator and not remains_administrator and len(active_administrators) <= 1:
            raise serializers.ValidationError('The last active administrator cannot be deactivated or demoted.')

        current_team_ids=list(Team.objects.filter(collectors__pk=target.pk).values_list('pk',flat=True).order_by('pk')) if removing_collector_candidate else []
        removing_collector='COLLECTOR' in (target.roles or []) and 'COLLECTOR' not in resulting_roles
        if removing_collector:
            has_outstanding_work=Assignment.objects.filter(
                team_id__in=current_team_ids,
                request__status__in=[CollectionRequest.Status.ASSIGNED, CollectionRequest.Status.IN_PROGRESS],
            ).exists()
            if has_outstanding_work:
                raise serializers.ValidationError({'roles':'COLLECTOR cannot be removed while the collector has outstanding ASSIGNED or IN_PROGRESS work.'})

        serializer.instance=target
        serializer.save()
        if was_active and not target.is_active:
            invalidate_user_authentication(target)
        if removing_collector:
            target.teams.remove(*current_team_ids)
        if 'roles' in serializer.validated_data and previous_roles != list(serializer.validated_data['roles']):
            StaffRoleAuditLog.objects.create(
                actor=self.request.user,
                target=target,
                action='STAFF_ROLE_CHANGED',
                previous_roles=previous_roles,
                new_roles=list(serializer.validated_data['roles']),
                reason=reason,
            )
