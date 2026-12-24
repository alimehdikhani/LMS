from django.shortcuts import get_object_or_404
from django.core.cache import cache
from django.db.models import Count
from rest_framework import viewsets,permissions, generics
from django_filters.rest_framework import DjangoFilterBackend
from rest_framework.filters import SearchFilter , OrderingFilter
from rest_framework.throttling import UserRateThrottle
from rest_framework.views import APIView
from rest_framework.response import Response
from notification.tasks import *    
from django.utils import timezone
from django_redis import get_redis_connection
from .models import *
from.serializers import *
from.permissions import *


class CourseViewset(viewsets.ModelViewSet):
    queryset = Course.objects.all().select_related('instructor').prefetch_related('videos').order_by('-created_at')
    serializer_class = CourseSerializer
    permission_classes = [permissions.IsAuthenticated]
    throttle_classes = [UserRateThrottle]

    filter_backends = [DjangoFilterBackend,SearchFilter, OrderingFilter]
    filterset_fields = ['level','category','status', 'price']

    search_fields = ['title', 'description']
    ordering_fields = ['created_at', 'price' , 'title']

    def perform_create(self, serializer):
        serializer.save(instructor=self.request.user)


    def get_permissions(self):
        if self.action in ['create' ,'update' , 'partial_update' , 'destroy']:
         return[IsInstructorOrAdmin]
    
        return super().get_permissions()



class UserEnrolledCourseview(generics.ListAPIView):
    serializer_class = EnrolmentSerializer
    permission_classes = [permissions.IsAuthenticated]


    def get_queryset(self):
        return Enrolment.objects.filter(user=self.request.user).select_related('course')



class RecomendedCourseView(generics.ListAPIView):
        serializer_class = CourseSerializer
        permission_classes = [permissions.IsAuthenticated]

        def get_queryset(self):
             key = f'recomended_'(self.request.user.id)
             cached_data = cache.get(key)
             if cached_data:
                 return cached_data

             courses = Course.objects.annotate(num_students=Count('enrolment')).filter(status='published').order_by('-num_students')[:5]
             cache.set(key , courses , 60 * 10)
             return courses
             

            
class CreateInVoiceView(generics.CreateAPIView):
    queryset = InVoice.objects.all()
    serializer_class = InVoiceSerializer
    permission_classes = [permissions.IsAuthenticated]

    def perform_create(self, serializer):
        course_id = self.request.data.get('course')
        course = self.get_object_or_404(course ,id=course_id , Status=course.Status.PUBLISHED)
        existing_invoice = InVoice.objects.filter(user=self.request.user, course=course , status=InVoice.STATUS.PENDING).first()
        if existing_invoice:
             serializers.instance = existing_invoice
        else:
            serializer.save(user=self.request.user , course=course ,amount=course.price)

            send_notification_task.delay(
                user_id = self.request.user.id,
                title = 'صدور فاکتر جدید',
                message= f'برای دوره {course.title} ایجاد شد'
            )

class PayInvoiceView(APIView):
    permission_classes = [permissions.IsAuthenticated]

    def post(self, request, invoice_id):
        InVoice = get_object_or_404(InVoice , id=invoice_id, user=self.request.user, status=InVoice.STATUS.PENDING)
        #bak_api_connection
        fake_referance_code = f'11:25:34.10:02:1403' # accepted
        InVoice.mark_paid(fake_referance_code)

        Enrolment.objects.get_or_create(user=request.user ,course=InVoice.course)

        send_notification_task.delay(
                        user_id = self.request.user.id,
                        title = 'پرداخت موفقیت آمیز بود',
                        message= f'پرداخت برای خرید دوره{InVoice.id} موفقیت امیز بود'
                    )
        


        return Response({'detail':'پرداخت با موفقیت انجام شد',  'peyment_referance':fake_referance_code})
        
           






        
    
    


