from django.urls import path, include
from rest_framework.routers import DefaultRouter
from .views import DiscountViewSet, CorporateAccountViewSet

router = DefaultRouter()
router.register(r'discounts', DiscountViewSet, basename='discount')
router.register(r'corporates', CorporateAccountViewSet, basename='corporate')

urlpatterns = [
    path('', include(router.urls)),
]
