from rest_framework import serializers
from .models import Ticket, TicketMassage


class TicketMassageSerializer(serializers.ModelSerializer):
    class Meta:
        model = TicketMassage
        fields = '__all__'
        read_only_fields = ['sender', 'ticket', 'created_at', 'is_admin_replay']


class TicketSerializer(serializers.ModelSerializer):
    massage = TicketMassageSerializer(source='messages', many=True, read_only=True)

    class Meta:
        model = Ticket
        fields = ['id', 'student', 'subject', 'assigned_to', 'created_at', 'massage']
        read_only_fields = ['student', 'created_at']
