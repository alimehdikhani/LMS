from django.urls import include, path
from rest_framework.routers import DefaultRouter
from .views import TicketMassageViewSet, TicketViewSet

router = DefaultRouter()
router.register('tickets', TicketViewSet, basename='ticket')
router.register('massages', TicketMassageViewSet, basename='massage')

urlpatterns = [
    path('', include(router.urls)),
]
