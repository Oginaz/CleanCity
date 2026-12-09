from rest_framework import serializers
from .models import User, Profile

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
