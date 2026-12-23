from rest_framework import generics, permissions
from rest_framework.throttling import ScopedRateThrottle
from rest_framework_simplejwt import views as jwt_views

from .models import User
from .serializers import (
    LoginSerializer,
    ProfileSerializer,
    RefreshSerializer,
    RegisterSerializer,
)


class RegisterView(generics.CreateAPIView[User]):
    serializer_class = RegisterSerializer
    authentication_classes = ()
    permission_classes = (permissions.AllowAny,)
    throttle_classes = (ScopedRateThrottle,)
    throttle_scope = "auth"


class LoginView(jwt_views.TokenObtainPairView):
    serializer_class = LoginSerializer
    throttle_classes = (ScopedRateThrottle,)
    throttle_scope = "auth"


class RefreshView(jwt_views.TokenRefreshView):
    serializer_class = RefreshSerializer
    throttle_classes = (ScopedRateThrottle,)
    throttle_scope = "auth"


class ProfileView(generics.RetrieveUpdateAPIView[User]):
    serializer_class = ProfileSerializer

    def get_object(self) -> User:
        user = self.request.user
        assert isinstance(user, User)  # noqa: S101  # guaranteed by IsAuthenticated
        return user
