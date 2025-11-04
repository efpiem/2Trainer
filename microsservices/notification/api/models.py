from django.db import models

# The representation of the Notification Model in the database


class Notification(models.Model):
    id_user = models.IntegerField()  # Links to the profile
    name = models.CharField(max_length=255)  # Name of the notification
    email = models.EmailField(max_length=255)  # Email of the recipient
    status = models.CharField(
        max_length=10,
        choices=[
            ("succeeded", "Succeeded"),
            ("failed", "Failed"),
            ("pending", "Pending"),
        ],
    )
    CreatedAt = models.DateTimeField(auto_now_add=True)  # Auto-set
    UpdatedAt = models.DateTimeField(auto_now=True)  # Auto-update

    def __str__(self):
        return f"Notification {self.idNotification} for {self.Email} - {self.Type}"
