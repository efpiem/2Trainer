import json
import os
from dotenv import load_dotenv
import pika
import requests

load_dotenv()
host = os.getenv("RABBIT_MQ_HOST", default="localhost")
port = os.getenv("RABBIT_MQ_PORT", default="5672")
params = pika.URLParameters(f"amqp://{host}:{port}")

NOTIFICATION_SERVICE_URL = "http://notification:8001"


connection = pika.BlockingConnection(params)

channel = connection.channel()

channel.queue_declare(queue="notification_email")


def callback(ch, method, properties, body):
    try:
        payload = json.loads(body)

        # Validate payload
        required_fields = ["email", "subject", "template", "context"]
        if not all(field in payload for field in required_fields):
            print(f" [!] Invalid payload: {payload}")
            return

        # Forward to Notification Service
        response = requests.post(NOTIFICATION_SERVICE_URL + "/send-email", json=payload)
        response.raise_for_status()
        print(f" [x] Successfully forwarded message: {payload}")
    except Exception as e:
        print(f" [!] Error processing message: {str(e)}")



channel.basic_consume(
    queue="notification_email", on_message_callback=callback, auto_ack=True
)

print(" [*] Waiting for messages. To exit press CTRL+C")

channel.start_consuming()

channel.close()
