from django.db import models
from django.contrib.auth.models import AbstractUser


class User(AbstractUser):
    first_name = models.CharField(max_length=128)
    last_name = models.CharField(max_length=128)
    email = models.EmailField(unique=True)
    role = models.CharField(
        max_length=50,
        choices=[
            ("admin", "Admin"),
            ("trainer", "Trainer"),
            ("customer", "Customer"),
        ],
    )
