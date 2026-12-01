from datetime import timedelta

from django.utils import timezone
from rest_framework.permissions import IsAuthenticated
from rest_framework.response import Response
from rest_framework.views import APIView

from services.accounts.permissions import IsAuditorOrAdmin
from services.occupancy.models import OccupancySnapshot
from services.warehouse.models import Pallet
from services.warehouse.operations import map_payload
from services.warehouse.serializers import PalletSerializer


class DashboardView(APIView):
    permission_classes = [IsAuthenticated, IsAuditorOrAdmin]

    def get(self, _request):
        warehouse = map_payload()
        today = timezone.now().date()
        start = today - timedelta(days=6)
        history = list(OccupancySnapshot.objects.filter(day__gte=start, day__lte=today))
        history_by_day = {row.day: row for row in history}
        series = []
        for offset in range(7):
            day = start + timedelta(days=offset)
            row = history_by_day.get(day)
            if day == today:
                occupied = warehouse["counts"]["occupied"]
                free = warehouse["counts"]["free"]
                synthetic = False
            elif row:
                occupied = row.occupied
                free = row.free
                synthetic = row.is_synthetic
            else:
                occupied = None
                free = None
                synthetic = True
            series.append(
                {
                    "date": day.isoformat(),
                    "occupied": occupied,
                    "free": free,
                    "is_synthetic": synthetic,
                }
            )
        pallets = Pallet.objects.filter(status=Pallet.Status.IN_STOCK).select_related("location")
        return Response(
            {
                "current": warehouse["counts"],
                "history": series,
                "history_definition": (
                    "Each daily point is occupied/free storage at end of that UTC day "
                    "across the 24 storage locations (A1 excluded). Seeded sample days "
                    "are marked is_synthetic=true and are not derived from live operations."
                ),
                "pallets": PalletSerializer(pallets, many=True).data,
            }
        )
