import django_filters
from django.core.cache import cache
from django.http import Http404
from django.shortcuts import get_object_or_404, render
from django.utils.decorators import method_decorator
from django.views.decorators.cache import cache_page
from django.views.generic import DetailView, ListView
from django_filters import FilterSet, NumberFilter
from django_filters.rest_framework import DjangoFilterBackend
from django.dispatch import receiver
from django.db.models.signals import post_save

from rest_framework.decorators import api_view
from rest_framework.exceptions import NotFound
from rest_framework.filters import OrderingFilter, SearchFilter
from rest_framework.generics import (
    ListCreateAPIView,
    RetrieveUpdateDestroyAPIView,
)
from rest_framework.pagination import PageNumberPagination
from rest_framework.response import Response
from rest_framework.throttling import *
from rest_framework.views import APIView
from rest_framework.viewsets import ModelViewSet, ReadOnlyModelViewSet

from .models import Profile
from .serializers import *
from auditlog.models import LogEntry
from rest_framework import viewsets
from.permissions import *





class ProfileFilter(django_filters.FilterSet):
    course_enrolled_min = django_filters.NumberFilter(
        field_name="course_enrolled", lookup_expr="gte"
    )
    course_enrolled_max = django_filters.NumberFilter(  # DÜZELTME: 'maax' -> 'max'
        field_name="course_enrolled", lookup_expr="lte"
    )
    rating_min = django_filters.NumberFilter(
        field_name="rating", lookup_expr="gte"
    )
    rating_max = django_filters.NumberFilter(
        field_name="rating", lookup_expr="lte"
    )

    class Meta:
        model = Profile
        fields = ["role", "location"]


class ProfilePagination(PageNumberPagination):
    page_size = 4
    page_size_query_param = "page_size"
    max_page_size = 10


@method_decorator(cache_page(60 * 5), name="dispatch")
class profilelistview(ReadOnlyModelViewSet):
    queryset = Profile.objects.all()
    serializer_class = ProfileSerializer
    permission_classes =[IsInstructorOrStaff]
    filter_backends = [DjangoFilterBackend, SearchFilter, OrderingFilter]
    filterset_class = ProfileFilter
    search_fields = ["full_name", "github_link"]
    ordering_fields = ["created_at", "rating", "full_name"]
    ordering = ["-created_at"]
    pagination_class = ProfilePagination



class profilelistcreateview(ListCreateAPIView):
    queryset = Profile.objects.all()
    serializer_class = ProfileSerializer














class ProfileNplusview(APIView):
    def get(self, request):
        profiles = Profile.objects.select_related('user')
        data = []
        for profile in profiles:
            data.append(
                {  # DÜZELTME: Normal parantez yerine süslü parantez açıldı
                    'full_name': profile.full_name,
                    'user': profile.user.first_name
                }  # DÜZELTME: Süslü parantez ile kapatıldı
            )
        return Response(data)


class LogEntryViewset(viewsets.ReadOnlyModelViewSet):
    queryset = LogEntry.objects.all().select_related('actor' , 'content_type')
    serializer_class = LogEntrySerializer