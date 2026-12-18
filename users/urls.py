from django.urls import include, path
from rest_framework.routers import DefaultRouter

from .views import *

router = DefaultRouter()
router.register(r"profiles", Profileview, basename="profile_viewset")
router.register(
    r"profilestest", ProfileTestviewset, basename="profile_viewset_test"
)
router.register(
    f"profilelogs", LogEntryViewset , basename= "profile_viewset_log"
)

urlpatterns = [
    # DİKKAT: path('', include(router.urls)) SATIRINI SİLDİK!
    # Çünkü URL'lerin 'viewset/' önekiyle başlamasını istiyoruz.
    # path('profiles/', profile_list_view, name='profile_list'),
    # path('profiles/', ProfilelistView.as_view(), name='profile_list'),
    # path('profiles/<int:pk>/', profile_detail_view, name='profile_detail'),
    # path('subscribe/', subscribe, name='subscribe'),
    path("fbv/profiles/", profile_list, name="fbv_profiles"),
    path(
        "cbv/profiles/",
        profilelistview.as_view({"get": "list"}),
        name="cbv_profiles",
    ),
    path(
        "cached/profiles/",
        profilecachedlistview.as_view({"get": "list"}),
        name="cached_profiles",
    ),
    path(
            "nPlusOne/profiles/",
            ProfileNplusview.as_view(),
            name="cached_profiles",
        ),
    path(
        "generics/profiles/",
        profilelistcreateview.as_view(),
        name="generics_profiles",
    ),
    path(
        "generics/profiles/<int:pk>/",
        ProfileRetrieveUpdateDestroyView.as_view(),
        name="generics_profile_detail",
    ),
    # TYPOTU DÜZELTTİK: 'viewsest' yerine 'viewset' yazdık.
    path("viewset/", include(router.urls)),
]
