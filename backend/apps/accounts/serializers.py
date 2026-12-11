from binascii import Error as BinasciiError
from django.contrib.auth import password_validation
from django.contrib.auth.tokens import default_token_generator
from django.utils.encoding import force_str
from django.utils.http import urlsafe_base64_decode
from rest_framework import serializers
from .models import User, Profile

CUSTOMER_ROLES = {'RESIDENT', 'BUSINESS'}
STAFF_ROLES = {'ADMIN', 'OPS_MANAGER', 'COLLECTOR'}

class UserSerializer(serializers.ModelSerializer):
    class Meta: model=User; fields=['id','email','first_name','last_name','phone','roles','date_joined']; read_only_fields=['id','roles','date_joined']

class RegisterSerializer(serializers.ModelSerializer):
    password=serializers.CharField(write_only=True,min_length=8); role=serializers.ChoiceField(choices=[('RESIDENT','Resident'),('BUSINESS','Business')],write_only=True,default='RESIDENT')
    class Meta: model=User; fields=['email','password','first_name','last_name','phone','role']
    def create(self,validated_data): role=validated_data.pop('role'); password=validated_data.pop('password'); return User.objects.create_user(password=password,roles=[role],**validated_data)

class ProfileSerializer(serializers.ModelSerializer):
    class Meta: model=Profile; fields='__all__'; read_only_fields=['user']

class LogoutSerializer(serializers.Serializer):
    refresh = serializers.CharField()


class StaffInvitationSerializer(serializers.ModelSerializer):
    roles = serializers.ListField(
        child=serializers.ChoiceField(choices=[choice for choice in User.Role.choices if choice[0] in STAFF_ROLES]),
        allow_empty=False,
    )

    class Meta:
        model = User
        fields = ['first_name', 'last_name', 'email', 'phone', 'roles']

    def validate_email(self, value):
        if User.objects.filter(email__iexact=value).exists():
            raise serializers.ValidationError('An account with this email already exists.')
        return value

    def validate_roles(self, value):
        if len(value) != len(set(value)):
            raise serializers.ValidationError('Roles must not contain duplicates.')
        if set(value) & CUSTOMER_ROLES:
            raise serializers.ValidationError('Customer roles cannot be assigned through staff invitations.')
        if 'ADMIN' in value and not self.context['request'].user.has_role('ADMIN'):
            raise serializers.ValidationError('Only an existing administrator can invite another administrator.')
        return value

    def create(self, validated_data):
        user = User.objects.create_user(password=None, **validated_data)
        user.set_unusable_password()
        user.save(update_fields=['password'])
        return user


class StaffPasswordSetupSerializer(serializers.Serializer):
    uid = serializers.CharField()
    token = serializers.CharField()
    password = serializers.CharField(write_only=True, min_length=8)

    def validate(self, attrs):
        try:
            user_id = force_str(urlsafe_base64_decode(attrs['uid']))
            user = User.objects.get(pk=user_id)
        except (BinasciiError, TypeError, ValueError, OverflowError, User.DoesNotExist):
            raise serializers.ValidationError({'token': 'This password setup link is invalid or has expired.'})
        if not set(user.roles or []) & STAFF_ROLES:
            raise serializers.ValidationError({'token': 'This password setup link is only valid for staff accounts.'})
        if user.has_usable_password():
            raise serializers.ValidationError({'token': 'This password setup link has already been used.'})
        if not user.is_active or not default_token_generator.check_token(user, attrs['token']):
            raise serializers.ValidationError({'token': 'This password setup link is invalid or has expired.'})
        password_validation.validate_password(attrs['password'], user)
        attrs['user'] = user
        return attrs

    def save(self, **kwargs):
        user = self.validated_data['user']
        user.set_password(self.validated_data['password'])
        user.save(update_fields=['password'])
        return user
