from rest_framework_simplejwt.authentication import JWTAuthentication

from .jwt import validate_auth_version


class CleanCityJWTAuthentication(JWTAuthentication):
    def get_user(self, validated_token):
        user = super().get_user(validated_token)
        validate_auth_version(user, validated_token)
        return user
