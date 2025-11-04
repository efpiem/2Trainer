from django.db import models


class Plan(models.Model):
    title = models.CharField(max_length=255)
    limit_clients = models.IntegerField()
    limit_classes = models.IntegerField()
    price = models.DecimalField(max_digits=10, decimal_places=2)
    description = models.TextField()
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    def __str__(self):
        return self.title


class Subscription(models.Model):
    id_user = models.IntegerField()
    id_user_stripe = models.CharField(max_length=255)
    id_subscription_stripe = models.CharField(max_length=255, blank=True, null=True)
    plan = models.ForeignKey(Plan, on_delete=models.CASCADE)
    status = models.CharField(
        max_length=10,
        choices=[
            ("active", "Active"),
            ("inactive", "Inactive"),
            ("canceled", "Canceled"),
        ],
    )
    started_at = models.DateTimeField(blank=True, null=True)
    ended_at = models.DateTimeField(blank=True, null=True)
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    def __str__(self):
        return f"{self.plan.title} - {self.status}"


class Payment(models.Model):
    id_user = models.IntegerField()
    id_subscription = models.ForeignKey(Subscription, on_delete=models.CASCADE)
    id_payment_stripe = models.CharField(max_length=255)
    status = models.CharField(
        max_length=10,
        choices=[
            ("succeeded", "Succeeded"),
            ("failed", "Failed"),
            ("pending", "Pending"),
        ],
    )
    amount = models.DecimalField(max_digits=10, decimal_places=2)
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    def __str__(self):
        return f"{self.id_user} - {self.amount}"
