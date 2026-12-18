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

@api_view(["GET"])
def profile_list(request):
    profiles = Profile.objects.all()
    serializer = ProfileSerializer(profiles, many=True)  # DÜZELTME: değişken adı serializer yapıldı
    return Response(serializer.data)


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
    filter_backends = [DjangoFilterBackend, SearchFilter, OrderingFilter]
    filterset_class = ProfileFilter
    search_fields = ["full_name", "github_link"]
    ordering_fields = ["created_at", "rating", "full_name"]
    ordering = ["-created_at"]
    pagination_class = ProfilePagination


class profilecachedlistview(ReadOnlyModelViewSet):
    queryset = Profile.objects.all()
    serializer_class = ProfileSerializer
    filter_backends = [DjangoFilterBackend, SearchFilter, OrderingFilter]
    filterset_class = ProfileFilter
    search_fields = ["full_name", "github_link"]
    ordering_fields = ["created_at", "rating", "full_name"]
    ordering = ["-created_at"]
    pagination_class = ProfilePagination


class profilelistcreateview(ListCreateAPIView):
    queryset = Profile.objects.all()
    serializer_class = ProfileSerializer


class ProfileRetrieveUpdateDestroyView(RetrieveUpdateDestroyAPIView):
    queryset = Profile.objects.all()
    serializer_class = ProfileSerializer


class Profileview(ModelViewSet):
    queryset = Profile.objects.all()
    serializer_class = ProfileSerializer


class Cachedview(APIView):
    def get(self, request):
        data = cache.get("profile_stats")
        if not data:
            total = Profile.objects.count()
            top_rating = Profile.objects.order_by("-rating").first()  # DÜZELTME: '-ratting' -> '-rating'
            data = {
                "count": total,
                "top_user": top_rating.full_name if top_rating else None,
            }
            cache.set("profile_stats", data, timeout=300)
        return Response(data)


@receiver(post_save, sender=Profile)
def clear_profile_cache(sender, instance, **kwargs):
    cache.delete("profile_stats")
    cache.delete_pattern("views.decorators.cache*")


class ProfileTestviewset(ReadOnlyModelViewSet):
    queryset = Profile.objects.all()
    serializer_class = ProfileSerializer

    def retrieve(self, request, *args, **kwargs):
        pk = kwargs.get("pk")
        if pk == 800:
            raise Http404("پروفایل پیدا نشد")
        return super().retrieve(request, *args, **kwargs)


# DÜZELTME: Fonksiyon ismi yukarıdaki api_view ile çakışmaması için değiştirildi
def print_profile_names(request): 
    profiles = Profile.objects.all()
    for profile in profiles:
        print(profile.user.first_name)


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