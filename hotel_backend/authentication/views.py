from django.contrib.auth.models import User
from rest_framework import viewsets
from rest_framework.permissions import IsAuthenticated, IsAdminUser, AllowAny
from rest_framework.response import Response
from .serializers import UserSerializer

# Import JWT views
from rest_framework_simplejwt.views import TokenObtainPairView, TokenRefreshView

# -----------------------------
# LOGIN & REFRESH
# -----------------------------
class LoginView(TokenObtainPairView):
    permission_classes = [AllowAny]

class RefreshTokenView(TokenRefreshView):
    permission_classes = [AllowAny]

# -----------------------------
# USER CRUD
# -----------------------------
class UserViewSet(viewsets.ModelViewSet):
    queryset = User.objects.all()
    serializer_class = UserSerializer

    def get_permissions(self):
        if self.action in ['list', 'update', 'partial_update', 'destroy']:
            return [IsAdminUser()]
        if self.action in ['create']:
            return [AllowAny()]
        return [IsAuthenticated()]

    def create(self, request, *args, **kwargs):
        """Override create to return only username and id after success"""
        serializer = self.get_serializer(data=request.data)
        serializer.is_valid(raise_exception=True)
        self.perform_create(serializer)
        user_data = {
            "id": serializer.instance.id,
            "username": serializer.instance.username
        }
        return Response(user_data, status=201)
