from django.db import models


class Client(models.Model):
    trainer_id = models.IntegerField(null=True)
    customer_id = models.IntegerField(null=True)
    status = models.CharField(
        choices=[
            ("active", "Active"),
            ("pending", "Pending"),
            ("inactive", "Inactive"),
        ]
    )
    invite_by = models.CharField(
        choices=[
            ("trainer", "Trainer"),
            ("customer", "Customer")
        ]
    )
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

class Class(models.Model):
    description = models.TextField()
    capacity = models.IntegerField()
    date = models.DateField()
    type_class = models.CharField(max_length=255)
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)


class ClassMember(models.Model):
    class_model_id = models.ForeignKey(Class, on_delete=models.CASCADE, null=True, db_column="class_model_id")
    client_id = models.ForeignKey(Client, on_delete=models.CASCADE, null=True, db_column="client_id")

class TrainingPlan(models.Model):
    client_id = models.ForeignKey(Client, on_delete=models.CASCADE, db_column="client_id")
    description = models.TextField()
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

class Workout(models.Model):
    training_plan_id = models.ForeignKey(TrainingPlan, on_delete=models.CASCADE, db_column="training_plan_id")
    title = models.CharField(max_length=255)
    description = models.TextField()
    date = models.DateField()
    done = models.SmallIntegerField()
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)
