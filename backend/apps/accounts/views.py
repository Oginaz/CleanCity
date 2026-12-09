from rest_framework import generics, status
from rest_framework.response import Response
from rest_framework.permissions import AllowAny, IsAuthenticated
from rest_framework_simplejwt.views import TokenObtainPairView, TokenRefreshView
from rest_framework_simplejwt.tokens import RefreshToken
from .models import User, Profile
from .serializers import LogoutSerializer, UserSerializer, RegisterSerializer, ProfileSerializer

class RegisterView(generics.CreateAPIView): queryset=User.objects.all(); serializer_class=RegisterSerializer; permission_classes=[AllowAny]
class LoginView(TokenObtainPairView): permission_classes=[AllowAny]
class RefreshView(TokenRefreshView): permission_classes=[AllowAny]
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
