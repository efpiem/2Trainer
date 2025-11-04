from rest_framework.test import APITestCase
from rest_framework import status
from .models import Notification

### This is an optional method of testing the implementation of CRUD methods (still in development)

### For testing at the moment use Postman to send requests manually.

class NotificationAPITestCase(APITestCase):
    def setUp(self):
        """
        Set up initial data for testing.
        """
        self.notification_data = {
            "ReferenceProfileId": 1,
            "Name": "Test Notification",
            "Email": "test@example.com",
            "Type": "email",
            "ReferenceDate": "2024-12-01",
        }
        self.notification = Notification.objects.create(**self.notification_data)

    def test_create_notification(self):
        """
        Test creating a notification.
        """
        response = self.client.post(
            "/api/notifications/",
            data=self.notification_data,
            content_type="application/json"
        )

        print("Create Notification Response:", response.data)  # Debugging
        self.assertEqual(response.status_code, status.HTTP_201_CREATED)
        self.assertEqual(response.data["Name"], self.notification_data["Name"])

    def test_list_notifications(self):
        """
        Test listing all notifications.
        """
        response = self.client.get("/api/notifications/")
        self.assertEqual(response.status_code, status.HTTP_200_OK)
        self.assertEqual(len(response.data), 1)

    def test_get_notification_detail(self):
        """
        Test retrieving a specific notification by ID.
        """
        response = self.client.get(f"/api/notifications/{self.notification.idNotification}/")
        self.assertEqual(response.status_code, status.HTTP_200_OK)
        self.assertEqual(response.data["Name"], self.notification_data["Name"])

    def test_update_notification(self):
        """
        Test updating a notification.
        """
        updated_data = {
            "ReferenceProfileId": self.notification.ReferenceProfileId,
            "Name": "Updated Notification",
            "Email": self.notification.Email,
            "Type": self.notification.Type,
            "ReferenceDate": str(self.notification.ReferenceDate),
        }
        response = self.client.put(
            f"/api/notifications/{self.notification.idNotification}/",
            data=updated_data,
            content_type="application/json"
        )

        print("Update Notification Response:", response.data)  # Debugging
        self.assertEqual(response.status_code, status.HTTP_200_OK)
        self.assertEqual(response.data["Name"], updated_data["Name"])

    def test_delete_notification(self):
        """
        Test deleting a notification.
        """
        response = self.client.delete(f"/api/notifications/{self.notification.idNotification}/")
        self.assertEqual(response.status_code, status.HTTP_204_NO_CONTENT)
        self.assertFalse(Notification.objects.filter(idNotification=self.notification.idNotification).exists())
