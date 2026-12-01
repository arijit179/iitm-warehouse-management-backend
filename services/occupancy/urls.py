from django.urls import path

from services.occupancy.views import DashboardView

urlpatterns = [
    path("", DashboardView.as_view(), name="dashboard"),
]
