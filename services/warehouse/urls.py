from django.urls import path

from services.warehouse.views import LoadView, LocationDetailView, UnloadView, WarehouseMapView

urlpatterns = [
    path("map/", WarehouseMapView.as_view(), name="warehouse-map"),
    path("locations/<str:code>/", LocationDetailView.as_view(), name="location-detail"),
    path("load/", LoadView.as_view(), name="warehouse-load"),
    path("unload/", UnloadView.as_view(), name="warehouse-unload"),
]
