import json
from django.http import HttpResponse
import requests


AUTH_SERVICE_URL = "http://profile:8000/authentication/token/verify"
EXCLUDED_PATHS = ["/subscriptions-webhook"]


class AuthenticationMiddleware:
    def __init__(self, get_response):
        self.get_response = get_response
        # One-time configuration and initialization.

    def __call__(self, request):
        if request.path in EXCLUDED_PATHS:
            return self.get_response(request)

        token = request.headers.get("Authorization")
        if not token:
            return HttpResponse(
                json.dumps({"detail": "Authentication credentials were not provided."}),
                content_type="application/json",
                status=401,
            )
        else:
            token = token.split(" ")[1]

            auth_response = requests.post(AUTH_SERVICE_URL, data={"token": token})

            if auth_response.status_code != 200:
                return HttpResponse(
                    json.dumps(
                        {"detail": "Authentication credentials were not provided."}
                    ),
                    content_type="application/json",
                    status=401,
                )

        return self.get_response(request)
