from rest_framework.views import APIView
from rest_framework.response import Response
from rest_framework import status
from .models import Notification
from .serializers import NotificationSerializer
from django.template.loader import render_to_string
from django.core.mail import send_mail
from django.conf import settings
from django.template.exceptions import TemplateDoesNotExist
import logging

logger = logging.getLogger(__name__)

class NotificationListCreateView(APIView):
    """
    Handles creating and listing notifications.
    """

    def get(self, request):
        """
        List all notifications.
        """
        notifications = Notification.objects.all()
        serializer = NotificationSerializer(notifications, many=True)
        logger.info("Notifications retrieved successfully")
        return Response(serializer.data)

    def post(self, request):
        """
        Create a new notification and send an email.
        """
        logger.info("Received POST request for notification creation")
        serializer = NotificationSerializer(data=request.data)
        if serializer.is_valid():
            notification = serializer.save()

            # Send email notification
            try:
                # Dynamically determine the email template and subject
                template = request.data.get("template", "general.html")
                subject = request.data.get("subject", f"Welcome {notification.name}")
                context = {
                    "name": notification.name,
                    "email": notification.email,
                }

                # Render the email template
                html_content = render_to_string(f"emails/{template}", context)

                # Send email
                send_mail(
                    subject=subject,
                    message="",
                    html_message=html_content,
                    from_email=settings.EMAIL_HOST_USER,
                    recipient_list=[notification.email],
                    fail_silently=False,
                )
                logger.info(f"Email sent successfully to {notification.email}")
                return Response(serializer.data, status=status.HTTP_201_CREATED)

            except TemplateDoesNotExist as e:
                logger.error(f"Email template not found: {e}")
                return Response(
                    {"error": f"Template not found: {str(e)}"},
                    status=status.HTTP_400_BAD_REQUEST,
                )
            except Exception as e:
                logger.error(f"Failed to send email: {e}", exc_info=True)
                return Response(
                    {"error": f"Failed to send email: {str(e)}"},
                    status=status.HTTP_500_INTERNAL_SERVER_ERROR,
                )

        logger.error(f"Invalid data for notification creation: {serializer.errors}")
        return Response(serializer.errors, status=status.HTTP_400_BAD_REQUEST)

class NotificationDetailView(APIView):
    """
    Handles retrieving, updating, and deleting a notification by ID.
    """

    def get(self, request, pk):
        """
        Retrieve a notification by ID.
        """
        try:
            notification = Notification.objects.get(pk=pk)
            serializer = NotificationSerializer(notification)
            logger.info(f"Notification retrieved successfully: {pk}")
            return Response(serializer.data)
        except Notification.DoesNotExist:
            logger.warning(f"Notification not found: {pk}")
            return Response(
                {"error": "Notification not found"}, status=status.HTTP_404_NOT_FOUND
            )

    def put(self, request, pk):
        """
        Update a notification by ID.
        """
        logger.warning("PUT method is not supported")
        return Response(
            {"error": "Update not supported"}, status=status.HTTP_405_METHOD_NOT_ALLOWED
        )

    def delete(self, request, pk):
        """
        Delete a notification by ID.
        """
        logger.warning("DELETE method is not supported")
        return Response(
            {"error": "Delete not supported"}, status=status.HTTP_405_METHOD_NOT_ALLOWED
        )


class SendEmailView(APIView):
    """
    Dedicated endpoint for sending emails using dynamic templates.
    """

    def post(self, request):
        payload = request.data

        # Validate payload
        required_fields = ["email", "subject", "template", "context"]
        missing_fields = [field for field in required_fields if field not in payload]
        if missing_fields:
            logger.error(f"Missing fields in email payload: {missing_fields}")
            return Response(
                {"error": f"Missing fields: {', '.join(missing_fields)}"},
                status=status.HTTP_400_BAD_REQUEST,
            )

        try:
            # Render email template
            html_message = render_to_string(f"emails/{payload['template']}", payload["context"])

            # Send email
            send_mail(
                subject=payload["subject"],
                message="",
                html_message=html_message,
                from_email=settings.EMAIL_HOST_USER,
                recipient_list=[payload["email"]],
                fail_silently=False,
            )
            logger.info(f"Email sent successfully to {payload['email']}")
            return Response({"message": "Email sent successfully."}, status=status.HTTP_200_OK)
        except TemplateDoesNotExist:
            logger.error(f"Email template not found: {payload['template']}")
            return Response(
                {"error": f"Template {payload['template']} not found."},
                status=status.HTTP_400_BAD_REQUEST,
            )
        except Exception as e:
            logger.error(f"Failed to send email: {e}", exc_info=True)
            return Response({"error": str(e)}, status=status.HTTP_500_INTERNAL_SERVER_ERROR)
