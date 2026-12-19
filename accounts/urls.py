from django.urls import include, path
from rest_framework_simplejwt.views import TokenRefreshView

from .views import *

urlpatterns = [
    path("api/auth/register/", RegisterApiView.as_view(), name="register"),
    path("api/auth/login/", CustomloginApiview.as_view(), name="login"),
    path("api/auth/refresh/", TokenRefreshView.as_view(), name="token_refresh"),
    path("api/auth/logout/", LogoutApiView.as_view(), name="logout"),
     path("api/auth/password_reset/request/", RequestPasswordResetView.as_view(), name="request-password-reset"),
      path("api/auth/password_reset/verify/", VerifyOtpAndResetPasswordView.as_view(), name="verify-otp-reset-password"),


]
