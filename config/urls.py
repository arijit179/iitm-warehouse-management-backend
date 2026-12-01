from django.contrib import admin
from django.urls import include, path

urlpatterns = [
    path("admin/", admin.site.urls),
    path("health/", include("services.health.urls")),
    path("api/auth/", include("services.accounts.urls")),
    path("api/warehouse/", include("services.warehouse.urls")),
    path("api/shuttle/", include("services.shuttle.urls")),
    path("api/dashboard/", include("services.occupancy.urls")),
]
