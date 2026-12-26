from celery import shared_task
from django.contrib.auth import get_user_model

User = get_user_model()


@shared_task
def send_ticket_notification(reciver_id, massage):
    if reciver_id:
        recipient = User.objects.filter(id=reciver_id).first()
        if recipient and recipient.phone:
            # send sms
            pass
    else:
        admins = User.objects.filter(is_staff=True)
        for admin in admins:
            if admin.phone:
                # send sms
                pass
