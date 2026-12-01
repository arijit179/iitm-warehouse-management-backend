from django.urls import path

from services.health.views import health

urlpatterns = [
    path("", health, name="health"),
]
