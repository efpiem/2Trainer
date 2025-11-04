from django.core.management.base import BaseCommand
from api.models import Class
from api.utils.messages import publish_notification_email
from datetime import datetime, timedelta

class Command(BaseCommand):
    help = "Send email reminders for upcoming classes"

    def handle(self, *args, **kwargs):
        now = datetime.now()
        next_24_hours = now + timedelta(hours=24)

        upcoming_classes = Class.objects.filter(date__gte=now, date__lte=next_24_hours)
        for class_instance in upcoming_classes:
            for member in class_instance.classmember_set.all():
                payload = {
                    "email": member.client_id.customer_id.email,
                    "subject": "Upcoming Class Reminder",
                    "template": "class_reminder.html",
                    "context": {
                        "class_description": class_instance.description,
                        "class_date": class_instance.date.strftime("%Y-%m-%d %H:%M:%S"),
                        "member_name": member.client_id.customer_id.name,
                    },
                }
                publish_notification_email(payload)

        self.stdout.write(self.style.SUCCESS("Successfully sent reminders for upcoming classes"))
