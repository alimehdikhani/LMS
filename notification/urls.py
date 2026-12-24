from django.urls import include, path
from rest_framework.routers import DefaultRouter
from .views import *




urlpatterns = [
   path('', NotificationListView.as_view() , name='notification-list'),


]
