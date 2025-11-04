from rest_framework.routers import DefaultRouter
from .views import ReservationViewSet, FolioViewSet

router = DefaultRouter()
router.register(r'reservations', ReservationViewSet, basename='reservation')
router.register(r'folios', FolioViewSet, basename='folio')

urlpatterns = router.urls
