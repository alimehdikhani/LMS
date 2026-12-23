from rest_framework import serializers
from .models import *


class CourseVideoSerializer(serializers.ModelSerializer):
    class Meta:
        model = CourseVideo
        fields = ['id', 'title', 'video_file', 'order']


class CourseSerializer(serializers.ModelSerializer):
    instructor_name = serializers.CharField(source='instructor.get_full_name', read_only=True)
    videos = CourseVideoSerializer(many=True, read_only=True)  # type: ignore

    class Meta:
        model = Course
        fields = '__all__'
        read_only_fields = ['instructor' ]


class EnrolmentSerializer(serializers.ModelSerializer):
    course_detail = CourseSerializer(read_only=True, source='course')  # type: ignore

    class Meta:
        model = Enrolment
        fields = '__all__'
        read_only_fields = ['user', 'enrolled_at']

class InVoiceSerializer(serializers.ModelSerializer):
    class Meta:
        model = InVoice
        fields = '__all__'
        read_only_fields = ['user' , 'amount' , 'status' , 'created_at ' , 'paid_at' , 'payment_referance']