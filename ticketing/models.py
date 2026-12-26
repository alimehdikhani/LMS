from django.db import models
from django.contrib.auth import get_user_model

# Create your models here.
user = get_user_model()

class Ticket(models.Model):
    student = models.ForeignKey(user, related_name='tickets' , on_delete=models.CASCADE)
    subject = models.CharField(max_length=255)
    created_at = models.DateTimeField(auto_now_add=True)
    assigned_to = models.ForeignKey(user , null=True , blank=True , related_name='assigned_tickets' , on_delete=models.SET_NULL)

    def __str__(self):
        return f'ticket #{self.id} by {self.student}'

class TicketMassage(models.Model):
    ticket = models.ForeignKey(Ticket , related_name='messages' , on_delete=models.CASCADE)
    sender = models.ForeignKey(user , on_delete=models.CASCADE)
    massage = models.TextField()
    created_at = models.DateTimeField(auto_now_add=True)
    is_admin_replay = models.BooleanField(default=False)

    def __str__(self):
        return f'massage by {self.sender} on ticket #{self.ticket.id}'
