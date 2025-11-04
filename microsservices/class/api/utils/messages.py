import json
import pika
from django.conf import settings

base_url = settings.BASE_URL

def publish_notification_email (email, subject, template, context, id_user=None, invite_by=None, token=None):
    try:
        if not email or not subject or not template or not isinstance(context, dict):
            raise ValueError("Invalid payload, 'email', 'subject', 'template', and 'context' are required.")


        if id_user and invite_by and token:
            accept_url = f"https://{base_url}/class/client/accept-invite/?id_user={id_user}&invite_by={invite_by}&token={token}"
            context["accept_url"] = accept_url

        payload = {
            "email": email,
            "subject": subject,
            "template": template,
            "context": context,
        }

        connection = pika.BlockingConnection(pika.ConnectionParameters(host="rabbitmq"))
        channel = connection.channel()
        channel.queue_declare(queue="notification_email")

        channel.basic_publish(
            exchange="",
            routing_key="notification_email",
            body=json.dumps(payload),
        )

        print(f" [x] Notification sent: {payload}")

        connection.close()
    except Exception as e:
        print(f"Failed to publish message: {e}")