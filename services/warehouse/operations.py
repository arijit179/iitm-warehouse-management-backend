from django.db import transaction
from django.utils import timezone
from rest_framework.exceptions import ValidationError

from services.warehouse.models import Location, Pallet


def map_payload():
    locations = Location.objects.select_related("pallet").all()
    occupied = 0
    free = 0
    serialized = []
    from services.warehouse.serializers import LocationSerializer

    for location in locations:
        data = LocationSerializer(location).data
        serialized.append(data)
        if location.kind == Location.Kind.STORAGE:
            if data["occupied"]:
                occupied += 1
            else:
                free += 1
    return {
        "locations": serialized,
        "counts": {"occupied": occupied, "free": free, "storage_total": occupied + free},
    }


@transaction.atomic
def load_pallet(*, pallet_number, barcode, item_name, quantity, destination):
    location = Location.objects.select_for_update().filter(code=destination).first()
    if location is None:
        raise ValidationError({"destination": "Unknown storage location."})
    if location.kind != Location.Kind.STORAGE:
        raise ValidationError({"destination": "A1 is the transfer point and cannot store a pallet."})
    existing = Pallet.objects.filter(location=location, status=Pallet.Status.IN_STOCK).select_for_update().first()
    if existing:
        raise ValidationError({"destination": f"{destination} is already occupied."})

    pallet = Pallet.objects.create(
        pallet_number=pallet_number,
        barcode=barcode,
        item_name=item_name,
        quantity=quantity,
        status=Pallet.Status.IN_STOCK,
        location=location,
        loaded_at=timezone.now(),
    )
    return pallet


@transaction.atomic
def unload_pallet(*, location_code):
    location = Location.objects.select_for_update().filter(code=location_code).first()
    if location is None:
        raise ValidationError({"location": "Unknown storage location."})
    if location.kind != Location.Kind.STORAGE:
        raise ValidationError({"location": "A1 does not hold warehouse stock."})
    pallet = Pallet.objects.select_for_update().filter(location=location, status=Pallet.Status.IN_STOCK).first()
    if pallet is None:
        raise ValidationError({"location": f"{location_code} is empty."})

    pallet.status = Pallet.Status.UNLOADED
    pallet.location = None
    pallet.unloaded_at = timezone.now()
    pallet.save(update_fields=["status", "location", "unloaded_at"])
    return pallet
