from django.urls import path
from . import views

urlpatterns = [
    path("plans", views.PlanListCreate.as_view(), name="plan_list_create_view"),
    path(
        "plans/<int:pk>",
        views.PlanRetrieveUpdateDestroy.as_view(),
        name="plan_retrieve_update_destroy_view",
    ),
    path(
        "subscriptions",
        views.SubscriptionListCreate.as_view(),
        name="subscription_list_create_view",
    ),
    path(
        "subscriptions/<int:pk>",
        views.SubscriptionRetrieveUpdateDestroy.as_view(),
        name="subscription_retrieve_update_destroy_view",
    ),
    path(
        "subscriptions/status/<int:id_user>",
        views.LastBillingStatusView.as_view(),
        name="last_billing_status_view",
    ),
    path(
        "subscriptions-webhook",
        views.subscriptions_webhook_view,
        name="subscriptions-webhook",
    ),
    path("payments", views.PaymentList.as_view(), name="payment_list_view"),
    path(
        "payments/<int:pk>",
        views.PaymentRetrieveUpdateDestroy.as_view(),
        name="payment_retrieve_update_destroy_view",
    ),
]
