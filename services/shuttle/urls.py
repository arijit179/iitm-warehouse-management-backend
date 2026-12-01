from django.urls import path

from services.shuttle.views import ShuttleStatusView

urlpatterns = [
    path("", ShuttleStatusView.as_view(), name="shuttle-status"),
]
