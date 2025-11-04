import json
import requests
from django.http import HttpResponse
from cryptography.fernet import Fernet
from django.conf import settings

secret_key = settings.SECRET_KEY

AUTH_SERVICE_URL = "http://profile:8000/authentication/token/verify"

class AuthenticationMiddleware:
    get_by_url = False

    def __init__(self, get_response):
        self.get_response = get_response
        # One-time configuration and initialization.

    def __call__(self, request):
        token = request.headers.get("Authorization")
        
        if token:
            self.get_by_url = False
        else:
            token = request.GET.get("token")
            if token is not None:
                self.get_by_url = True
        
        if not token:
            return HttpResponse(
                json.dumps({"detail": "Authentication credentials were not provided."}),
                content_type="application/json",
                status=401,
            )
        else:
            if self.get_by_url:
                token = self.decrypt_token(token)

            if token.startswith("Bearer "):
                token = token.split(" ")[1]
            
            auth_response = requests.post(AUTH_SERVICE_URL, data={"token": token})

            if auth_response.status_code != 200:
                return HttpResponse(
                    json.dumps({"detail": "Authentication credentials were not provided."}),
                    content_type="application/json",
                    status=401,
                )

        return self.get_response(request)
    
    def decrypt_token(self, encrypted_token):
        fernet = Fernet(secret_key)
        decrypted_token = fernet.decrypt(encrypted_token.encode()).decode()
        return decrypted_token