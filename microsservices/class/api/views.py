from rest_framework import generics, status
from rest_framework.response import Response
from datetime import datetime
from .models import *
from .serializers import *
from .utils.http import HttpClient
from .utils.messages import publish_notification_email
from rest_framework.decorators import api_view
from django.http import HttpResponse
from cryptography.fernet import Fernet
from django.conf import settings
from django.urls import reverse


secret_key = settings.SECRET_KEY

class ClassListCreate(generics.ListCreateAPIView):
    serializer_class = ClassSerializer

    def get_queryset(self):
        return Class.objects.all()

    def create(self, request, *args, **kwargs):
        try:
            
            description = request.data.get("description")
            capacity = request.data.get("capacity")
            date_str = request.data.get("date")
            type_class = request.data.get("type_class")

            try:
                date = datetime.strptime(date_str, "%d-%m-%Y").date()
            except ValueError:
                return Response(
                    {"error": "Date must be in the format DD-MM-YYYY"},
                    status=status.HTTP_400_BAD_REQUEST,
                )
            
            class_customer = Class.objects.create(
                description=description,
                capacity=capacity,
                date=date,
                type_class=type_class,
            )

            class_customer.save()
        
        except Exception as e:
            return Response({"error": str(e)}, status=status.HTTP_400_BAD_REQUEST)
        
        return Response(
            {
                "message":"Class created successfully", "id":class_customer.id
            },
            status=status.HTTP_201_CREATED
        )     
class ClassRetrieveUpdateDestroy(generics.RetrieveUpdateDestroyAPIView):
    queryset = Class.objects.all()
    serializer_class = ClassSerializer
    lookup_field = "pk"

class ClientListCreate(generics.ListCreateAPIView):
    serializer_class = ClientSerializer

    def get_queryset(self):
        return Client.objects.all()
    
    def create(self, request, *args, **kwargs):
        try:
            
            token = request.headers.get("Authorization")
            token = token.split(" ")[1]

            fernet = Fernet(secret_key)
            encrypted_token = fernet.encrypt(token.encode()).decode()

            trainer_id = request.data.get("trainer_id")
            customer_id = request.data.get("customer_id")
            status_client = request.data.get("status")
            invite_by = request.data.get("invite_by")
            
            if not invite_by:
                return Response(
                    {"error": "You need to provide the invite_by"},
                    status = status.HTTP_400_BAD_REQUEST,
                )

            if not status:
                return Response(
                    {"error": "You need to provide a status"},
                    status = status.HTTP_400_BAD_REQUEST,
                )

            if trainer_id and customer_id and trainer_id == customer_id:
                return Response(
                    {"error": "trainer_id and customer_id cannot be the same."},
                    status=status.HTTP_400_BAD_REQUEST,
                )
            
            try:
                trainer = None
                if trainer_id:
                    trainer = HttpClient().get(f"http://profile:8000/user/{trainer_id}")
                    if trainer["role"] != "trainer":
                        return Response(
                            {"error": "Provided trainer_id does not correspond to a trainer role."},
                            status=status.HTTP_400_BAD_REQUEST,
                        )
            except Exception as e:
                trainer = None

            try:
                customer = None
                if customer_id:
                    customer = HttpClient().get(f"http://profile:8000/user/{customer_id}")
                    if customer["role"] != "customer":
                        return Response(
                            {"error": "Provided customer_id does not correspond to a customer role."},
                            status=status.HTTP_400_BAD_REQUEST,
                        )
            except Exception as e:
                customer = None


            if not trainer and not customer:
                return Response(
                    {"error": "Both profiles not found"},
                    status=status.HTTP_404_NOT_FOUND,
                )


            current_client = Client.objects.filter(
                trainer_id=trainer_id,
                customer_id=customer_id
            ).first()

            if current_client:
                return Response(
                    {"error": "You already is a Client"},
                    status=status.HTTP_400_BAD_REQUEST,
                )

            client = Client.objects.create(
                trainer_id=trainer_id,
                customer_id=customer_id,
                status=status_client,
                invite_by=invite_by,
            )
            
            

            try:
                if "customer" in invite_by:
                    publish_notification_email(
                        trainer.get("email"),
                        "Customer Request",
                        "client-customer.html",
                        context=
                        {
                            "trainer_name": trainer.get("first_name"), 
                            "customer_name": customer.get("first_name")
                        },
                        id_user=trainer_id,
                        invite_by="customer",
                        token=encrypted_token
                    )
                    client.save()
                    return Response(
                        {"message": "Client request email queued."},
                        status = status.HTTP_200_OK                
                    )
                else:
                    publish_notification_email(
                        customer.get("email"),
                        "Trainer Request",
                        "client-trainer.html",
                        context=
                        {
                            "customer_name": customer.get("first_name"), 
                            "trainer_name": trainer.get("first_name")
                        },
                        id_user=customer_id,
                        invite_by="trainer",
                        token=encrypted_token
                    )
                    client.save()
                    return Response(
                        {"message": "Client request email queued."},
                        status = status.HTTP_200_OK                
                    )
            except Exception as e:
                return Response({"error": f"Failed to publish notification: {str(e)}"}, status=status.HTTP_500_INTERNAL_SERVER_ERROR)

            
        except Exception as e:
            return Response(
                {"error":str(e)},
                status=status.HTTP_400_BAD_RESQUEST
            )
        # return Response(
        #     {"message": "Client created successfully", "id": client.id}, 
        #     status=status.HTTP_201_CREATED
        # )

    @api_view(['GET'])
    def accept_invite(request):
        if request.method == "GET":
            id_user = request.query_params.get("id_user")
            invite_by = request.query_params.get("invite_by")
        else:
            id_user = request.data.get("id_user")
            invite_by = request.data.get("invite_by")

        if not id_user or not invite_by:
            return Response(
                {"error": "User ID and invite_by are required."},
                status=status.HTTP_400_BAD_REQUEST,
            )

        filter_args = {
            "status": "pending",
            "invite_by": invite_by,
        }

        if invite_by == "customer":
            filter_args["trainer_id"] = id_user
        elif invite_by == "trainer":
            filter_args["customer_id"] = id_user
        else:
            return Response(
                {"error": "Invalid invite_by value."},
                status=status.HTTP_400_BAD_REQUEST,
            )

        client = Client.objects.filter(**filter_args).first()

        if not client:
            return Response(
                {"error": "No pending invite found for this user."},
                status=status.HTTP_404_NOT_FOUND,
            )

        client.status = "active"
        client.save()

        return HttpResponse(
            "<script>alert('Invite Accepted Successfully!'); window.close();</script>",
            content_type="text/html",
        )



class ClientRetrieveUpdateDestroy(generics.RetrieveUpdateDestroyAPIView):
    queryset = Client.objects.all()
    serializer_class = ClientSerializer
    lookup_field = "pk"

class ClassMemberListCreate(generics.ListCreateAPIView):
    serializer_class = ClassMemberSerializer
    
    def get_queryset(self):
        return ClassMember.objects.all()
    
    def create(self, request, *args, **kwargs):
        try:
            client_id = request.data.get("client_id")
            class_id = request.data.get("class_model_id")

            try:
                client_instance = Client.objects.get(id=client_id)
            except Exception as e:
                return Response(
                    {"error": "Client not found"},
                    status=status.HTTP_404_NOT_FOUND,
                )
            
            if client_instance.status == "pending":
                return Response(
                    {
                        "error": "Client status must be 'active' to create a classmember."
                    },
                    status=status.HTTP_422_UNPROCESSABLE_ENTITY
                )
            
            try:
                class_instance = Class.objects.get(id=class_id)
            except Exception as e:
                return Response(
                    {"error": "Class not found"},
                    status=status.HTTP_404_NOT_FOUND,
                )
            
            class_date = class_instance.date.strftime("%d/%m/%Y")

            try:
                user_trainer = HttpClient().get(f"http://profile:8000/user/{client_instance.trainer_id}")

            except Exception as e:
                return Response(
                    {"error": "Trainer not found"},
                    status=status.HTTP_404_NOT_FOUND,
                )
            
            try:
                user_costumer = HttpClient().get(f"http://profile:8000/user/{client_instance.customer_id}")

            except Exception as e:
                return Response(
                    {"error": "Customer not found"},
                    status=status.HTTP_404_NOT_FOUND,
                )

            classMemeber = ClassMember.objects.create(
                class_model_id=class_instance,
                client_id=client_instance
            )
            try:
                publish_notification_email(
                    user_trainer.get("email"),
                        "Class Reminder",
                        "class-member.html",
                        context=
                        {
                            "trainer_name": user_trainer.get("first_name"), 
                            "customer_name": user_costumer.get("first_name"),
                            "class_name": class_instance.description,
                            "class_date": class_date
                        }
                )
                publish_notification_email(
                    user_costumer.get("email"),
                        "Class Reminder",
                        "class-member.html",
                        context=
                        {
                            "trainer_name": user_trainer.get("first_name"), 
                            "customer_name": user_costumer.get("first_name"),
                            "class_name": class_instance.description,
                            "class_date": class_date
                        }
                )
                classMemeber.save()
                return Response(
                    {"message": "Client request email queued."},
                    status = status.HTTP_200_OK                
                )
            except Exception as e:
                return Response({"error": f"Failed to publish notification: {str(e)}"}, status=status.HTTP_500_INTERNAL_SERVER_ERROR)
            
        
        except Exception as e:
            return Response(
                {"error":str(e)},
                status=status.HTTP_400_BAD_REQUEST
            )
        # return Response(
        #     {"message":"ClassMember created successfully", "id":classMemeber.id},
        #     status=status.HTTP_201_CREATED
        # )        
    


class ClassMemberRetrieveUpdateDestroy(generics.RetrieveUpdateDestroyAPIView):
    queryset = ClassMember.objects.all()
    serializer_class = ClassMemberSerializer
    lookup_field = "pk"

class TrainingPlanListCreate(generics.ListCreateAPIView):
    serializer_class = TrainingPlanSerializer

    def get_queryset(self):
        return TrainingPlan.objects.all()
    
    def create(self, request, *args, **kwargs):
        try:
            client_id = request.data.get("client_id")

            try:
                if client_id:
                    client_instance = Client.objects.get(id=client_id)
            except Exception as e:
                return Response(
                    {"error": "Client not found"},
                    status=status.HTTP_404_NOT_FOUND
                )
            
            description = request.data.get("description")
            

            try:
                HttpClient().get(f"http://profile:8000/user/{client_instance.trainer_id}")

            except Exception as e:
                return Response(
                    {"error": "Trainer not found"},
                    status=status.HTTP_404_NOT_FOUND,
                )
            
            try:
                HttpClient().get(f"http://profile:8000/user/{client_instance.customer_id}")

            except Exception as e:
                return Response(
                    {"error": "Customer not found"},
                    status=status.HTTP_404_NOT_FOUND,
                )

            trainingPlan = TrainingPlan.objects.create(
                client_id=client_instance,
                description=description
            )
            
            trainingPlan.save()

        except Exception as e:
            return Response(
                {"error":str(e)},
                status=status.HTTP_400_BAD_RESQUEST
            )
        return Response(
            {"message": "Training Plan created successfully", "id":trainingPlan.id}, 
            status=status.HTTP_201_CREATED
        )
    

class TrainingPlanRetrieveUpdateDestroy(generics.RetrieveUpdateDestroyAPIView):
    queryset = TrainingPlan.objects.all()
    serializer_class = TrainingPlanSerializer
    lookup_field = "pk"

class WorkoutListCreate(generics.ListCreateAPIView):
    serializer_class = WorkoutSerializer

    def get_queryset(self):
        return Workout.objects.all()
    
    def create(self, request, *args, **kwargs):
        try:
            training_plan_id = request.data.get("training_plan_id")
            
            if not training_plan_id:
                return Response(
                    {"error": "Training Plan ID is required"}
                )

            try:
                TrainingPlan.objects.get(id=training_plan_id)
            except Exception as e:
                return Response(
                    {"error": "Training Plan not found"},
                    status=status.HTTP_404_NOT_FOUND,
                )
            
            title = request.data.get("title")
            description = request.data.get("description")
            date_str = request.data.get("date")
            done = request.data.get("done", 0)

            try:
                date = datetime.strptime(date_str, "%d-%m-%Y").date()
            except ValueError:
                return Response(
                    {"error": "Date must be in the format DD-MM-YYYY"},
                    status=status.HTTP_400_BAD_REQUEST,
                )

            training_plan_instance = TrainingPlan.objects.get(id=training_plan_id)
            workout = Workout.objects.create(
                training_plan_id=training_plan_instance,
                title=title,
                description=description,
                date=date,
                done=done,
            )
            workout.save()
            
        except Exception as e:
            return Response(
                {"error":str(e)},
                status=status.HTTP_400_BAD_RESQUEST
            )
        return Response(
            {"message": "Workout created successfully", "id": workout.id}, 
            status=status.HTTP_201_CREATED
        )

class WorkoutRetrieveUpdateDestroy(generics.RetrieveUpdateDestroyAPIView):
    queryset = Workout.objects.all()
    serializer_class = WorkoutSerializer
    lookup_field = "pk"

    def update(self, request, *args, **kwargs):
        partial = kwargs.pop('partial', False)
        instance = self.get_object()
        data = request.data.copy()

        if 'date' in data:
            try:
                data['date'] = datetime.strptime(data['date'], "%d-%m-%Y").strftime("%Y-%m-%d")
            except ValueError:
                return Response(
                    {"error": "Date must be in the format DD-MM-YYYY."},
                    status=status.HTTP_400_BAD_REQUEST,
                )

        serializer = self.get_serializer(instance, data=data, partial=partial)
        serializer.is_valid(raise_exception=True)
        self.perform_update(serializer)

        return Response(serializer.data, status=status.HTTP_200_OK)
