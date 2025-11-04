from django.urls import path, include
from rest_framework.routers import DefaultRouter
from .views import LoginView, RefreshTokenView, UserViewSet

router = DefaultRouter()
router.register(r'users', UserViewSet, basename='user')

urlpatterns = [
    path('auth/login/', LoginView.as_view(), name='token_obtain_pair'),
    path('auth/refresh/', RefreshTokenView.as_view(), name='token_refresh'),
    path('', include(router.urls)),
]
