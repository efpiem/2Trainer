from rest_framework import generics
from .models import User
from .serializers import UserSerializer
from rest_framework.permissions import AllowAny, IsAdminUser, IsAuthenticated
from .permissions import IsFromMicrosservice, AnyPermission
from django.contrib.auth.hashers import make_password
from rest_framework.views import APIView
from rest_framework.response import Response
from rest_framework import status
from rest_framework.permissions import IsAuthenticated
from rest_framework_simplejwt.tokens import RefreshToken
from rest_framework_simplejwt.exceptions import TokenError
import pika
import json
from django.contrib.auth.tokens import default_token_generator
from django.utils.http import urlsafe_base64_encode
from django.utils.http import urlsafe_base64_decode
from django.utils.encoding import force_bytes
from django.urls import reverse
from django.utils.encoding import force_str
from api.utils.messages import publish_notification_email


class UserListCreate(generics.ListCreateAPIView):
    queryset = User.objects.all()
    serializer_class = UserSerializer

    def get_permissions(self):
        if self.request.method == "POST":
            return [AllowAny()]
        return [AnyPermission(IsAuthenticated, IsFromMicrosservice)]

    def perform_create(self, serializer):
        password = make_password(self.request.data["password"])
        serializer.save(password=password)


class UserRetrieveUpdateDestroy(generics.RetrieveUpdateDestroyAPIView):
    queryset = User.objects.all()
    serializer_class = UserSerializer
    lookup_field = "pk"

    def get_permissions(self):
        return [AnyPermission(IsAuthenticated, IsFromMicrosservice)]

    def perform_update(self, serializer):
        serializer.save()

        if "password" in self.request.data:
            password = make_password(self.request.data["password"])
            serializer.save(password=password)


class LogoutView(APIView):
    permission_classes = [IsAuthenticated]

    def post(self, request):
        try:
            refresh_token = request.data["refresh"]
            token = RefreshToken(refresh_token)
            token.blacklist()
            return Response(
                {"message": "Logged out successfully."}, status=status.HTTP_200_OK
            )

        except KeyError:
            return Response(
                {"error": "Refresh token is required."},
                status=status.HTTP_400_BAD_REQUEST,
            )

        except TokenError:
            return Response(
                {"error": "Invalid token."}, status=status.HTTP_400_BAD_REQUEST
            )

        except Exception as e:
            return Response(
                {"error": f"Something went wrong: {str(e)}"},
                status=status.HTTP_400_BAD_REQUEST,
            )


class ForgotPasswordRequestView(APIView):
    permission_classes = [AllowAny]

    def post(self, request):
        email = request.data.get('email')
        if not email:
            return Response({"error": "Email is required."}, status=status.HTTP_400_BAD_REQUEST)

        try:
            user = User.objects.get(email=email)
        except User.DoesNotExist:
            return Response({"error": "User with this email does not exist."}, status=status.HTTP_404_NOT_FOUND)

        token = default_token_generator.make_token(user)
        uid = urlsafe_base64_encode(force_bytes(user.pk))
        reset_link = request.build_absolute_uri(
            reverse('reset-password', kwargs={'uidb64': uid, 'token': token})
        )

        # Publish notification
        try:
            publish_notification_email(
                email=email,
                subject="Password Reset Request",
                template="password_reset.html",
                context={"name": user.first_name, "reset_link": reset_link},
            )
            return Response({"message": "Password reset email queued."}, status=status.HTTP_200_OK)
        except Exception as e:
            return Response({"error": f"Failed to publish notification: {str(e)}"}, status=status.HTTP_500_INTERNAL_SERVER_ERROR)


class ResetPasswordView(APIView):
    permission_classes = [AllowAny]

    def post(self, request, uidb64, token):
        new_password = request.data.get("password")
        if not new_password:
            return Response(
                {"error": "Password is required."}, status=status.HTTP_400_BAD_REQUEST
            )

        try:
            uid = force_str(urlsafe_base64_decode(uidb64))
            user = User.objects.get(pk=uid)
        except (User.DoesNotExist, ValueError, TypeError, OverflowError):
            return Response(
                {"error": "Invalid user."}, status=status.HTTP_400_BAD_REQUEST
            )

        if not default_token_generator.check_token(user, token):
            return Response(
                {"error": "Invalid or expired token."},
                status=status.HTTP_400_BAD_REQUEST,
            )

        user.set_password(new_password)
        user.save()

        return Response(
            {"message": "Password reset successful."}, status=status.HTTP_200_OK
        )


class RegistrationCompleteView(APIView):
    permission_classes = [AllowAny]

    def post(self, request):
        user_data = request.data 
        if "email" not in user_data or "name" not in user_data:
            return Response(
                {"error": "Both 'email' and 'name' are required."},
                status=status.HTTP_400_BAD_REQUEST,
            )

        # Publish notification
        try:
            publish_notification_email(
                email=user_data["email"],
                subject="Registration Complete",
                template="registration_complete.html",
                context={"name": user_data["name"]},
            )
            return Response({"message": "Registration complete, notification queued."}, status=status.HTTP_201_CREATED)
        except Exception as e:
            return Response({"error": f"Failed to publish notification: {str(e)}"}, status=status.HTTP_500_INTERNAL_SERVER_ERROR)
