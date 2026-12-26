from django.shortcuts import get_object_or_404
from rest_framework import viewsets
from rest_framework.permissions import IsAuthenticated

from .models import Ticket, TicketMassage
from .permissions import IsStudentOrStaff
from .serializers import TicketMassageSerializer, TicketSerializer


class TicketViewSet(viewsets.ModelViewSet):
    serializer_class = TicketSerializer
    permission_classes = [IsAuthenticated, IsStudentOrStaff]

    def get_queryset(self):
        queryset = Ticket.objects.select_related('student', 'assigned_to').prefetch_related('messages')
        user = self.request.user
        if user.is_staff:
            return queryset
        return queryset.filter(student=user)

    def perform_create(self, serializer):
        ticket = serializer.save(student=self.request.user)
        TicketMassage.objects.create(
            ticket=ticket,
            sender=self.request.user,
            massage=self.request.data.get('massage', ''),
            is_admin_replay=False,
        )


class TicketMassageViewSet(viewsets.ModelViewSet):
    serializer_class = TicketMassageSerializer
    permission_classes = [IsAuthenticated, IsStudentOrStaff]

    def get_queryset(self):
        queryset = TicketMassage.objects.select_related('ticket', 'sender')
        user = self.request.user
        if user.is_staff:
            return queryset
        return queryset.filter(ticket__student=user)

    def perform_create(self, serializer):
        ticket_queryset = Ticket.objects.all()
        if not self.request.user.is_staff:
            ticket_queryset = ticket_queryset.filter(student=self.request.user)

        ticket = get_object_or_404(ticket_queryset, id=self.request.data.get('ticket_id'))
        serializer.save(
            sender=self.request.user,
            ticket=ticket,
            is_admin_replay=self.request.user.is_staff,
        )
