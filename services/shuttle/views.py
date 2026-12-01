from rest_framework.permissions import IsAuthenticated
from rest_framework.response import Response
from rest_framework.views import APIView

from services.shuttle.models import Shuttle
from services.shuttle.serializers import ShuttleSerializer


class ShuttleStatusView(APIView):
    permission_classes = [IsAuthenticated]

    def get(self, _request):
        shuttle = Shuttle.objects.order_by("id").first()
        if shuttle is None:
            return Response({"detail": "No shuttle is configured."}, status=404)
        return Response(ShuttleSerializer(shuttle).data)
