from django.contrib.auth import authenticate
from rest_framework.views import APIView
from rest_framework.response import Response
from rest_framework import status
from api.utils.messages import publish_notification_email
from datetime import datetime
from rest_framework.permissions import AllowAny


class LoginView(APIView):
    """
    Handles user login and sends a notification email on successful login.
    """
    permission_classes = [AllowAny]  # Public endpoint

    def post(self, request):
        email = request.data.get("email")
        password = request.data.get("password")

        if not email or not password:
            return Response(
                {"error": "Email and password are required."},
                status=status.HTTP_400_BAD_REQUEST,
            )

        # Authenticate the user
        user = authenticate(username=email, password=password)
        if user is None:
            return Response(
                {"error": "Invalid email or password."},
                status=status.HTTP_401_UNAUTHORIZED,
            )

        # Prepare RabbitMQ payload for login notification
        login_time = datetime.now().strftime("%Y-%m-%d %H:%M:%S")
        try:
            publish_notification_email(
                email=user.email,
                subject="Login Alert",
                template="login_alert.html",
                context={
                    "name": user.first_name,
                    "login_time": login_time,
                    "app_name": "2TRAINER",
                },
            )
        except Exception as e:
            print(f"Failed to send login notification: {e}")
            return Response(
                {"error": "Failed to send login notification."},
                status=status.HTTP_500_INTERNAL_SERVER_ERROR,
            )

        return Response(
            {"message": "Login successful."},
            status=status.HTTP_200_OK,
        )
