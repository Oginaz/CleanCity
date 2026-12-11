from django.contrib.auth import get_user_model
from rest_framework_simplejwt.exceptions import AuthenticationFailed
from rest_framework_simplejwt.serializers import TokenObtainPairSerializer, TokenRefreshSerializer
from rest_framework_simplejwt.settings import api_settings


AUTH_VERSION_CLAIM = 'auth_version'


def validate_auth_version(user, token):
    if token.get(AUTH_VERSION_CLAIM) != user.auth_version:
        raise AuthenticationFailed('Authentication token is no longer valid.', code='authentication_version_mismatch')


class CleanCityTokenObtainPairSerializer(TokenObtainPairSerializer):
    @classmethod
    def get_token(cls, user):
        token = super().get_token(user)
        token[AUTH_VERSION_CLAIM] = user.auth_version
        return token


class CleanCityTokenRefreshSerializer(TokenRefreshSerializer):
    def validate(self, attrs):
        refresh = self.token_class(attrs['refresh'])
        user_id = refresh.payload.get(api_settings.USER_ID_CLAIM)
        if user_id is None:
            raise AuthenticationFailed('No active account found for the given token.', code='no_active_account')

        try:
            user = get_user_model().objects.get(**{api_settings.USER_ID_FIELD: user_id})
        except get_user_model().DoesNotExist as exc:
            raise AuthenticationFailed('No active account found for the given token.', code='no_active_account') from exc

        if not user.is_active:
            raise AuthenticationFailed('No active account found for the given token.', code='no_active_account')

        validate_auth_version(user, refresh)
        return super().validate(attrs)
