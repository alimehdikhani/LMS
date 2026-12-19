from datetime import timedelta
from django.contrib.auth import login, logout
from django.utils import timezone
from rest_framework import generics, permissions
from rest_framework.response import Response
from rest_framework.views import APIView
from rest_framework_simplejwt.tokens import RefreshToken
from rest_framework_simplejwt.views import TokenObtainPairView
from.tasks import *
from .permissions import *
from .serializers import *


class RegisterApiView(generics.CreateAPIView):
    serializer_class = RegisterSerializer

    def perform_create(self, serializer):
        User = serializer.save()
        login(self.request, User)
        return User


class CustomloginApiview(TokenObtainPairView):
    serializer_class = CustomTokenObtainPairSerializer


class LogoutApiView(APIView):
    permission_classes = [permissions.IsAuthenticated & IsOwner]

    def post(self, request):
        try:
            refresh_token = request.data.get("refresh")
            token = RefreshToken(refresh_token)
            token.blacklist()
            logout(request)
            return Response({"detail": "کاربر با موفقیت خارج شد "}, status=200)

        except Exception:
            return Response({"detail": "توکن اشتباه بود"}, status=400)


class RequestPasswordResetView(generics.GenericAPIView):
    serializer_class = RequestPasswordResetSerializer

    def post(self, request):
        serializer = self.get_serializer(data=request.data)
        serializer.is_valid(raise_exception=True)
        phone = serializer.validated_data['phone']

        try:
            user = User.objects.get(phone=phone)
        except User.DoesNotExist:
            return Response({'detail': 'کاربری با این شماره یافت نشد'})

        otp_instance,created = PasswordResetOtp.objects.get_or_create(phone=phone, is_used=False)
        otp_code = otp_instance.generate_otp()

        send_otp_sms_task.delay(phone,otp_code)
        return Response({'detail' :'کد تایید ارسال شد'},status=200)

class VerifyOtpAndResetPasswordView(generics.GenericAPIView):
    serializer_class = VerifyOtpAndResetPasswordSerializer

    def post(self,request):
        serializer = self.get_serializer(data=request.data)
        serializer.is_valid(raise_exception=True) 
        phone = serializer.validated_data['phone']
        otp_code = serializer.validated_data['otp_code']
        new_password = serializer.validated_data['new_password']

        try:
            otp_instance = PasswordResetOtp.objects.filter(
                phone= phone,
                otp_code= otp_code,
                is_used=False,
                created_at__gte=timezone.now()-timedelta(minutes=10)
            ).latest('created_at')
        except PasswordResetOtp.DoesNotExist:
            return Response({'detail :' 'کد تایید منقضی شده است '},status=400)


        user=User.objects.get(phone=phone)
        user.set_password(new_password)
        user.save()

        return Response({'detail : ''رمز عبور با موفقیت تغییر یافت'},status=200)
