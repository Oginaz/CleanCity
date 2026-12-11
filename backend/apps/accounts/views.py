from django.conf import settings
from django.contrib.auth.tokens import default_token_generator
from django.db import transaction
from django.utils.encoding import force_bytes
from django.utils.http import urlsafe_base64_encode
from rest_framework import generics, status
from rest_framework.response import Response
from rest_framework.permissions import AllowAny, IsAuthenticated
from rest_framework_simplejwt.views import TokenObtainPairView, TokenRefreshView
from rest_framework_simplejwt.tokens import RefreshToken
from .models import User, Profile
from .jwt import CleanCityTokenObtainPairSerializer, CleanCityTokenRefreshSerializer
from apps.accounts.permissions import AdminOnly
from .serializers import LogoutSerializer, UserSerializer, RegisterSerializer, ProfileSerializer, StaffInvitationSerializer, StaffPasswordSetupSerializer
from .services import send_staff_invitation

class RegisterView(generics.CreateAPIView): queryset=User.objects.all(); serializer_class=RegisterSerializer; permission_classes=[AllowAny]
class LoginView(TokenObtainPairView):
    permission_classes=[AllowAny]
    serializer_class=CleanCityTokenObtainPairSerializer

class RefreshView(TokenRefreshView):
    permission_classes=[AllowAny]
    serializer_class=CleanCityTokenRefreshSerializer
class LogoutView(generics.GenericAPIView):
    serializer_class = LogoutSerializer
    permission_classes = [IsAuthenticated]

    def post(self, request):
        serializer = self.get_serializer(data=request.data)
        serializer.is_valid(raise_exception=True)

        try:
            RefreshToken(serializer.validated_data['refresh']).blacklist()
        except Exception:
            return Response(
                {'detail': 'Invalid refresh token.'},
                status=status.HTTP_400_BAD_REQUEST
            )

        return Response(status=status.HTTP_204_NO_CONTENT)

class MeView(generics.RetrieveUpdateAPIView):
    serializer_class=UserSerializer; permission_classes=[IsAuthenticated]
    def get_object(self): return self.request.user

class ProfileView(generics.RetrieveUpdateAPIView):
    serializer_class=ProfileSerializer; permission_classes=[IsAuthenticated]
    def get_object(self): profile,_=Profile.objects.get_or_create(user=self.request.user); return profile


class StaffInvitationView(generics.CreateAPIView):
    serializer_class=StaffInvitationSerializer
    permission_classes=[AdminOnly]

    @transaction.atomic
    def perform_create(self, serializer):
        user = serializer.save()
        uid = urlsafe_base64_encode(force_bytes(user.pk))
        token = default_token_generator.make_token(user)
        transaction.on_commit(lambda: send_staff_invitation(user, uid, token))


class StaffPasswordSetupView(generics.CreateAPIView):
    serializer_class=StaffPasswordSetupSerializer
    permission_classes=[AllowAny]

    def create(self, request, *args, **kwargs):
        serializer = self.get_serializer(data=request.data)
        serializer.is_valid(raise_exception=True)
        serializer.save()
        return Response({'detail': 'Password set successfully.'}, status=status.HTTP_200_OK)
