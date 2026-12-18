import logging

from django.core.exceptions import PermissionDenied as django_permission_denied
from django.http import Http404
from rest_framework import status
from rest_framework.exceptions import (
    NotAuthenticated,
    NotFound,
    PermissionDenied,
    ValidationError,
)
from rest_framework.response import Response
from rest_framework.views import exception_handler

logger = logging.getLogger(__name__)


def custom_exception_handler(exc, context):
    # DRF'nin varsayılan hata yakalayıcısını çağır
    response = exception_handler(exc, context)
    view = context.get("view", None)

    # Eğer hata DRF tarafından yakalanamadıysa (500 hatası) logla
    if response is None or response.status_code >= 500:
        logger.error(f"Unhandled exception in {view}: {exc}", exc_info=True)

    if isinstance(exc, ValidationError):
        return Response(
            {
                "status": "error",  # Tırnak içindeki : kaldırıldı
                "message": "اطلاعات معتبر نیست",
                "errors": response.data if response else None,
            },
            status=status.HTTP_400_BAD_REQUEST,
        )

    elif isinstance(exc, NotAuthenticated):
        return Response(
            {
                "status": "fail",
                "message": "شما لاگین نیستید",  # massage -> message
            },
            status=status.HTTP_401_UNAUTHORIZED,
        )

    # DRF'nin PermissionDenied'ı ve Django'nun PermissionDenied'ı için
    elif isinstance(exc, (PermissionDenied, django_permission_denied)):
        return Response(
            {
                "status": "fail",
                "message": "دسترسی ممنوع است",  # massage -> message
            },
            status=status.HTTP_403_FORBIDDEN,
        )

    # Hem Django Http404 hem de DRF NotFound'u yakala
    elif isinstance(exc, (Http404, NotFound)):
        return Response(
            {
                "status": "fail",
                "message": "آدرس مورد نظر یافت نشد",  # massage -> message
            },
            status=status.HTTP_404_NOT_FOUND,
        )

    # Eğer response None ise (Sunucu hatası)
    elif response is None:
        return Response(
            {
                "status": "error",
                "message": "خطایی در سمت سرور رخ داده است",  # massage -> message
            },
            status=status.HTTP_500_INTERNAL_SERVER_ERROR,
        )

    # Diğer tüm DRF hataları için varsayılan response'u dön
    return response
