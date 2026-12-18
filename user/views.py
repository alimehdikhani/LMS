from django.shortcuts import get_object_or_404, render

from .models import *


def profile_list_view(request):
    profiles = Profile.objects.select_related("user")
    return render(request, "", ("profiles:profiles"))


def profile_detail_view(request, pk):
    profile = get_object_or_404(Profile, pk=pk)
    return render(request, "", ("profile:profile"))
