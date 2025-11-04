from django.urls import path
from . import views

urlpatterns = [
    path("user", views.UserListCreate.as_view(), name="user_list_create_view"),
    path(
        "user/<int:pk>",
        views.UserRetrieveUpdateDestroy.as_view(),
        name="user_retrieve_update_destroy_view",
    ),
    path("logout", views.LogoutView.as_view(), name="logout_view"),
    path(
        "forgot-password",
        views.ForgotPasswordRequestView.as_view(),
        name="forgot-password",
    ),
    path(
        "reset-password/<uidb64>/<token>",
        views.ResetPasswordView.as_view(),
        name="reset-password",
    ),
    path(
        "registration-complete",
        views.RegistrationCompleteView.as_view(),
        name="registration_complete",
    ),
]
