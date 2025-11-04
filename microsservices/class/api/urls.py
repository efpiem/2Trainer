from django.urls import path
from . import views

urlpatterns = [
    path("class", views.ClassListCreate.as_view(), name="class_list_create_view"),
    path(
        "class/<int:pk>",
        views.ClassRetrieveUpdateDestroy.as_view(),
        name="class_retrieve_update_destroy_view",
    ),
    path("client", views.ClientListCreate.as_view(), name="client_list_create_view"),
    path("client/accept-invite/",
        views.ClientListCreate.accept_invite,
        name="accept_invite_view",
    ),
    path(
        "client/<int:pk>",
        views.ClientRetrieveUpdateDestroy.as_view(),
        name="client_retrieve_update_destroy_view",
    ),
    path(
        "class-member",
        views.ClassMemberListCreate.as_view(),
        name="class_member_list_create_view",
    ),
    path(
        "class-member/<int:pk>",
        views.ClassMemberRetrieveUpdateDestroy.as_view(),
        name="class_member_retrieve_update_destroy_view",
    ),
    path(
        "training-plan",
        views.TrainingPlanListCreate.as_view(),
        name="training_plan_list_create_view",
    ),
    path(
        "training-plan/<int:pk>",
        views.TrainingPlanRetrieveUpdateDestroy.as_view(),
        name="training_plan_retrieve_update_destroy_view",
    ),
    path("workout", views.WorkoutListCreate.as_view(), name="workout_list_create_view"),
    path(
        "workout/<int:pk>",
        views.WorkoutRetrieveUpdateDestroy.as_view(),
        name="workout_retrieve_update_destroy_view",
    ),
]
