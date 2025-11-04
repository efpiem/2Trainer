import pika
import json


def publish_notification_email(email, subject, template, context):
    """
    Publish an email notification to RabbitMQ.

    Args:
        email (str): The recipient's email address.
        subject (str): The email subject.
        template (str): The template name to use for the email.
        context (dict): The context for the template (dynamic values).

    Raises:
        ValueError: If required fields are missing in the payload.
        Exception: For RabbitMQ connection or publishing issues.
    """
    try:
        # Validate payload
        if not email or not subject or not template or not isinstance(context, dict):
            raise ValueError(
                "Invalid payload. 'email', 'subject', 'template', and 'context' are required."
            )

        # Prepare payload
        payload = {
            "email": email,
            "subject": subject,
            "template": template,
            "context": context,
        }

        # Connect to RabbitMQ
        connection = pika.BlockingConnection(pika.ConnectionParameters(host="rabbitmq"))
        channel = connection.channel()
        channel.queue_declare(queue="notification_email")

        # Publish the message
        channel.basic_publish(
            exchange="",
            routing_key="notification_email",
            body=json.dumps(payload),
        )
        print(f" [x] Notification sent: {payload}")

        connection.close()

    except Exception as e:
        print(f"Failed to publish notification: {e}")
        raise
