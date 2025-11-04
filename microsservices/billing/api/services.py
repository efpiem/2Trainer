from .models import Subscription, Payment
import datetime
import stripe
from .utils.messages import publish_notification_email
from .utils.http import HttpClient


def handle_subscription_created(event):
    stripe_subscription = stripe.Subscription.retrieve(
        event.data.get("object").get("id")
    )

    subscription = Subscription.objects.get(id_user_stripe=stripe_subscription.customer)
    subscription.id_subscription_stripe = stripe_subscription.id
    subscription.status = "active"
    subscription.started_at = datetime.date.fromtimestamp(stripe_subscription.created)
    subscription.save()

    return subscription


def handle_subscription_deleted(event):
    stripe_subscription = stripe.Subscription.retrieve(
        event.data.get("object").get("id")
    )

    subscription = Subscription.objects.get(
        id_subscription_stripe=stripe_subscription.id
    )
    subscription.status = "canceled"
    subscription.ended_at = datetime.date.fromtimestamp(stripe_subscription.canceled_at)
    subscription.save()

    return subscription


def handle_invoice_created(event):
    stripe_invoice = stripe.Invoice.retrieve(event.data.get("object").get("id"))

    subscription = Subscription.objects.get(
        id_subscription_stripe=stripe_invoice.subscription
    )

    payment = Payment.objects.create(
        id_user=subscription.id_user,
        id_subscription=subscription,
        id_payment_stripe=stripe_invoice.id,
        status="pending",
        amount=stripe_invoice.amount_due / 100,
    )
    payment.save()


def handle_invoice_paid(event):
    stripe_invoice = stripe.Invoice.retrieve(event.data.get("object").get("id"))

    payment = Payment.objects.get(id_payment_stripe=stripe_invoice.id)
    payment.status = "succeeded"

    subscription = Subscription.objects.get(
        id_subscription_stripe=stripe_invoice.subscription
    )

    id_user = subscription.id_user

    try:
        user = HttpClient().get(f"http://profile:8000/user/{id_user}")

        publish_notification_email(
            user.get("email"),
            "Subscription paid",
            "subscription_paid.html",
            {"first_name": user.get("first_name")},
        )
    except Exception as e:
        print(f"User not found: {e}")

    payment.save()


def handle_invoice_payment_failed(event):
    stripe_invoice = stripe.Invoice.retrieve(event.data.get("object").get("id"))

    payment = Payment.objects.get(id_payment_stripe=stripe_invoice.id)
    payment.status = "failed"
    payment.save()
