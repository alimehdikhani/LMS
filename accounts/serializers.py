from django.contrib.auth import authenticate
from rest_framework import serializers
from rest_framework_simplejwt.serializers import TokenObtainPairSerializer

from .models import *


class RegisterSerializer(serializers.ModelSerializer):
    password = serializers.CharField(write_only=True, min_length=8)

    class Meta:
        model = User
        fields = ["phone", "first_name", "last_name", "password"]

        def create(self, validated_data):
            return User.objects.create_user(**validated_data)


class CustomTokenObtainPairSerializer(TokenObtainPairSerializer):

    @classmethod
    def get_token(cls, user):
        token = super().get_token(user)

        token["id"] = user.id
        token["first_name"] = user.first_name
        token["last_name"] = user.last_name
        token["is_staff"] = user.is_staff
        token["phone"] = user.phone

        return token

    def validate(self, attrs):
        date = super().validate(attrs)
        user = self.user

        date["user"] = {
            "id": user.id,
            "first_name": user.first_name,
            "last_name": user.last_name,
            "is_staff": user.is_staff,
            "phone": user.phone,
        }
        return date
class RequestPasswordResetSerializer(serializers.Serializer):
    phone =serializers.CharField(max_length=11)

class VerifyOtpAndResetPasswordSerializer(serializers.Serializer):
    phone = serializers.CharField(max_length=11)
    otp_code = serializers.CharField(max_length=6)
    new_password= serializers.CharField(max_length=30)
