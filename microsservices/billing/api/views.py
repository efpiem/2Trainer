from rest_framework import generics, status
from .models import Plan, Subscription, Payment
from .serializers import PlanSerializer, SubscriptionSerializer, PaymentSerializer
from rest_framework.response import Response
from rest_framework.decorators import api_view
import stripe
from .services import (
    handle_subscription_created,
    handle_subscription_deleted,
    handle_invoice_created,
    handle_invoice_paid,
    handle_invoice_payment_failed,
)
from django.conf import settings
from .utils.http import HttpClient
from .utils.messages import publish_notification_email

stripe.api_key = settings.STRIPE_SECRET_KEY


class PlanListCreate(generics.ListCreateAPIView):
    queryset = Plan.objects.all()
    serializer_class = PlanSerializer


class PlanRetrieveUpdateDestroy(generics.RetrieveUpdateDestroyAPIView):
    queryset = Plan.objects.all()
    serializer_class = PlanSerializer
    lookup_field = "pk"


class SubscriptionListCreate(generics.ListCreateAPIView):
    serializer_class = SubscriptionSerializer

    def get_queryset(self):
        return Subscription.objects.all()

    def create(self, request, *args, **kwargs):
        try:
            id_user = request.data.get("id_user")
            id_plan = request.data.get("plan")
            if not id_user:
                return Response(
                    {"error": "You must be authenticated to create a subscription"},
                    status=status.HTTP_401_UNAUTHORIZED,
                )

            if not id_plan:
                return Response(
                    {"error": "You must inform a plan to create a subscription"},
                    status=status.HTTP_400_BAD_REQUEST,
                )

            try:
                user = HttpClient().get(f"http://profile:8000/user/{id_user}")
            except Exception as e:
                print(e)
                return Response(
                    {"error": "User not found"},
                    status=status.HTTP_404_NOT_FOUND,
                )

            plan = Plan.objects.filter(id=id_plan).first()
            if not plan:
                return Response(
                    {"error": "Plan not found"},
                    status=status.HTTP_404_NOT_FOUND,
                )

            current_subscription = Subscription.objects.filter(
                id_user=id_user, status="active"
            ).first()

            if current_subscription:
                return Response(
                    {"error": "You already have an active subscription"},
                    status=status.HTTP_400_BAD_REQUEST,
                )

            stripe_customer = stripe.Customer.create(email=user.get("email"))

            session = stripe.checkout.Session.create(
                line_items=[
                    {
                        "price": "price_1QQbecJRaZEin7Xd0mbOkzV4",
                        "quantity": 1,
                    },
                ],
                mode="subscription",
                success_url="http://localhost:8002/checkout/success",
                cancel_url="http://localhost:8002/checkout/canceled",
                automatic_tax={"enabled": True},
                customer=stripe_customer.id,
                customer_update={"address": "auto"},
            )

            customer = Subscription.objects.create(
                id_user=id_user,
                id_user_stripe=stripe_customer.id,
                plan_id=id_plan,
                status="inactive",
            )

            publish_notification_email(
                user.get("email"),
                "Subscription created",
                "subscription_created.html",
                {"first_name": user.get("first_name")},
            )

            customer.save()
        except Exception as e:
            return Response({"error": str(e)}, status=status.HTTP_400_BAD_REQUEST)

        return Response({"url": session.url}, status=status.HTTP_201_CREATED)


class SubscriptionRetrieveUpdateDestroy(generics.RetrieveUpdateDestroyAPIView):
    queryset = Subscription.objects.all()
    serializer_class = SubscriptionSerializer
    lookup_field = "pk"


class LastBillingStatusView(generics.RetrieveAPIView):
    serializer_class = SubscriptionSerializer

    def get(self, request, *args, **kwargs):
        id_user = self.kwargs.get("id_user")
        if not id_user:
            return Response(
                {"error": "You must provide a user ID"},
                status=status.HTTP_400_BAD_REQUEST,
            )

        last_subscription = (
            Subscription.objects.filter(id_user=id_user).order_by("-created_at").first()
        )
        if not last_subscription:
            return Response(
                {"error": "No subscriptions found for this user"},
                status=status.HTTP_404_NOT_FOUND,
            )

        return Response(
            {"status": last_subscription.status},
            status=status.HTTP_200_OK,
        )


@api_view(["POST"])
def subscriptions_webhook_view(request):
    payload = request.body
    sig_header = request.META["HTTP_STRIPE_SIGNATURE"]

    try:
        event = stripe.Webhook.construct_event(
            payload, sig_header, settings.STRIPE_WEBHOOK_SECRET
        )
    except Exception as e:
        return Response(
            {
                "error": str(e),
                "payload": payload,
                "sig_header": sig_header,
            },
            status=status.HTTP_400_BAD_REQUEST,
        )

    if event["type"] == "customer.subscription.created":
        handle_subscription_created(event)
    elif event["type"] == "customer.subscription.deleted":
        handle_subscription_deleted(event)
    elif event["type"] == "invoice.created":
        handle_invoice_created(event)
    elif event["type"] == "invoice.paid":
        handle_invoice_paid(event)
    elif event["type"] == "invoice.payment_failed":
        handle_invoice_payment_failed(event)

    return Response(status=status.HTTP_200_OK)


class PaymentList(generics.ListAPIView):
    queryset = Payment.objects.all()
    serializer_class = PaymentSerializer


class PaymentRetrieveUpdateDestroy(generics.RetrieveUpdateDestroyAPIView):
    queryset = Payment.objects.all()
    serializer_class = PaymentSerializer
    lookup_field = "pk"
