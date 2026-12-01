from rest_framework import status
from rest_framework.permissions import IsAuthenticated
from rest_framework.response import Response
from rest_framework.views import APIView

from services.accounts.permissions import IsTechnicianOrAdmin
from services.warehouse.models import Location
from services.warehouse.operations import load_pallet, map_payload, unload_pallet
from services.warehouse.serializers import LoadSerializer, LocationSerializer, UnloadSerializer


class WarehouseMapView(APIView):
    permission_classes = [IsAuthenticated]

    def get(self, _request):
        return Response(map_payload())


class LocationDetailView(APIView):
    permission_classes = [IsAuthenticated]

    def get(self, _request, code):
        location = Location.objects.select_related("pallet").filter(code=code.upper()).first()
        if location is None:
            return Response({"detail": "Location not found."}, status=status.HTTP_404_NOT_FOUND)
        return Response(LocationSerializer(location).data)


class LoadView(APIView):
    permission_classes = [IsTechnicianOrAdmin]

    def post(self, request):
        serializer = LoadSerializer(data=request.data)
        serializer.is_valid(raise_exception=True)
        pallet = load_pallet(**serializer.validated_data)
        payload = map_payload()
        payload["message"] = f"Pallet {pallet.pallet_number} loaded to {pallet.location.code}."
        return Response(payload, status=status.HTTP_201_CREATED)


class UnloadView(APIView):
    permission_classes = [IsTechnicianOrAdmin]

    def post(self, request):
        serializer = UnloadSerializer(data=request.data)
        serializer.is_valid(raise_exception=True)
        pallet = unload_pallet(location_code=serializer.validated_data["location"])
        payload = map_payload()
        payload["message"] = (
            f"Pallet {pallet.pallet_number} returned through A1 and removed from warehouse stock."
        )
        return Response(payload)
