from django.urls import include, path
from rest_framework.routers import DefaultRouter
from .views import *

router = DefaultRouter()
router.register(r'courses' , CourseViewset , basename="courses")


urlpatterns = [
     path("peyment/invoice/", CreateInVoiceView.as_view(), name="create-invoice"),
      path("peyment/invoice/<int:invoice_id>/", PayInvoiceView.as_view(), name="pay-invoice"),
     path("my_enrollments/", UserEnrolledCourseview.as_view(), name="my-ment"),
     path("recomended/", RecomendedCourseView.as_view(), name="recomended-courses"),
     path('' , include(router.urls)),
     



]
