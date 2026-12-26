from django.contrib.auth import get_user_model
from rest_framework import status
from rest_framework.test import APITestCase

from .models import Ticket
from .tasks import send_ticket_notification

User = get_user_model()


class TicketingAPITests(APITestCase):
    def setUp(self):
        self.student = User.objects.create_user(
            phone='09120000001',
            password='pass12345',
            first_name='Ali',
            last_name='Student',
        )
        self.other_student = User.objects.create_user(
            phone='09120000002',
            password='pass12345',
            first_name='Reza',
            last_name='Other',
        )
        self.staff = User.objects.create_user(
            phone='09120000003',
            password='pass12345',
            first_name='Admin',
            last_name='User',
            is_staff=True,
        )
        self.tickets_url = '/ticketing/tickets/'
        self.messages_url = '/ticketing/massages/'

    def create_ticket(self):
        self.client.force_authenticate(self.student)
        return self.client.post(
            self.tickets_url,
            {'subject': 'Course access', 'massage': 'I cannot open the lesson'},
            format='json',
        )

    def test_create_ticket_creates_initial_message_and_returns_nested_messages(self):
        response = self.create_ticket()

        self.assertEqual(response.status_code, status.HTTP_201_CREATED, response.data)
        ticket = Ticket.objects.get()
        self.assertEqual(ticket.student, self.student)
        self.assertEqual(ticket.messages.count(), 1)
        self.assertEqual(ticket.messages.first().massage, 'I cannot open the lesson')
        self.assertEqual(len(response.data['massage']), 1)
        self.assertEqual(response.data['massage'][0]['massage'], 'I cannot open the lesson')

    def test_messages_route_uses_message_viewset_and_is_filtered_by_owner(self):
        ticket = Ticket.objects.create(student=self.student, subject='Course access')
        ticket.messages.create(sender=self.student, massage='Initial message')

        self.client.force_authenticate(self.student)
        response = self.client.get(self.messages_url)
        self.assertEqual(response.status_code, status.HTTP_200_OK)
        self.assertEqual(len(response.data), 1)

        self.client.force_authenticate(self.other_student)
        response = self.client.get(self.messages_url)
        self.assertEqual(response.status_code, status.HTTP_200_OK)
        self.assertEqual(len(response.data), 0)

        self.client.force_authenticate(self.staff)
        response = self.client.get(self.messages_url)
        self.assertEqual(response.status_code, status.HTTP_200_OK)
        self.assertEqual(len(response.data), 1)

    def test_student_cannot_reply_to_another_students_ticket(self):
        ticket = Ticket.objects.create(student=self.student, subject='Course access')
        self.client.force_authenticate(self.other_student)

        response = self.client.post(
            self.messages_url,
            {'ticket_id': ticket.id, 'massage': 'Unauthorized reply'},
            format='json',
        )

        self.assertEqual(response.status_code, status.HTTP_404_NOT_FOUND)

    def test_owner_and_staff_can_reply_and_staff_flag_is_set(self):
        ticket = Ticket.objects.create(student=self.student, subject='Course access')

        self.client.force_authenticate(self.student)
        response = self.client.post(
            self.messages_url,
            {'ticket_id': ticket.id, 'massage': 'Student reply'},
            format='json',
        )
        self.assertEqual(response.status_code, status.HTTP_201_CREATED, response.data)
        self.assertFalse(response.data['is_admin_replay'])

        self.client.force_authenticate(self.staff)
        response = self.client.post(
            self.messages_url,
            {'ticket_id': ticket.id, 'massage': 'Staff reply'},
            format='json',
        )
        self.assertEqual(response.status_code, status.HTTP_201_CREATED, response.data)
        self.assertTrue(response.data['is_admin_replay'])

    def test_ticket_notification_task_runs_directly(self):
        send_ticket_notification(self.student.id, 'test')
        send_ticket_notification(None, 'test')
