from django.contrib import admin
from django.urls import path, include
from .views import Home

urlpatterns = [
    path("admin", admin.site.urls),
    path("authentication/", include("authentication.urls")),
    path("hello", Home.as_view()),
    path("", include("api.urls")),
]
