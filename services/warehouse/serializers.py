import re

from rest_framework import serializers

from services.warehouse.models import Location, Pallet

LOCATION_RE = re.compile(r"^[A-E][1-5]$")


class PalletSerializer(serializers.ModelSerializer):
    location_code = serializers.CharField(source="location.code", allow_null=True)

    class Meta:
        model = Pallet
        fields = (
            "id",
            "pallet_number",
            "barcode",
            "item_name",
            "quantity",
            "status",
            "location_code",
            "loaded_at",
            "unloaded_at",
        )


class LocationSerializer(serializers.ModelSerializer):
    occupied = serializers.SerializerMethodField()
    pallet = serializers.SerializerMethodField()

    class Meta:
        model = Location
        fields = ("code", "column", "row", "kind", "occupied", "pallet")

    def get_occupied(self, obj):
        if obj.kind == Location.Kind.TRANSFER:
            return False
        return hasattr(obj, "pallet") and obj.pallet is not None and obj.pallet.status == Pallet.Status.IN_STOCK

    def get_pallet(self, obj):
        pallet = getattr(obj, "pallet", None)
        if pallet is None or pallet.status != Pallet.Status.IN_STOCK:
            return None
        return PalletSerializer(pallet).data


class LoadSerializer(serializers.Serializer):
    pallet_number = serializers.CharField(max_length=32)
    barcode = serializers.CharField(max_length=64)
    item_name = serializers.CharField(max_length=120)
    quantity = serializers.IntegerField(min_value=1, max_value=1_000_000)
    destination = serializers.CharField(max_length=2)

    def validate_pallet_number(self, value):
        value = value.strip()
        if not value:
            raise serializers.ValidationError("Pallet number is required.")
        if Pallet.objects.filter(pallet_number__iexact=value, status=Pallet.Status.IN_STOCK).exists():
            raise serializers.ValidationError("This pallet number is already in warehouse stock.")
        return value

    def validate_barcode(self, value):
        value = value.strip()
        if not value:
            raise serializers.ValidationError("Barcode is required.")
        if Pallet.objects.filter(barcode__iexact=value, status=Pallet.Status.IN_STOCK).exists():
            raise serializers.ValidationError("This barcode is already assigned to a pallet in stock.")
        return value

    def validate_item_name(self, value):
        value = value.strip()
        if not value:
            raise serializers.ValidationError("Item name is required.")
        return value

    def validate_destination(self, value):
        value = value.strip().upper()
        if not LOCATION_RE.match(value):
            raise serializers.ValidationError("Destination must be a grid code from A1 to E5.")
        if value == "A1":
            raise serializers.ValidationError("A1 is the transfer point and cannot store a pallet.")
        return value


class UnloadSerializer(serializers.Serializer):
    location = serializers.CharField(max_length=2)

    def validate_location(self, value):
        value = value.strip().upper()
        if not LOCATION_RE.match(value):
            raise serializers.ValidationError("Location must be a grid code from A1 to E5.")
        if value == "A1":
            raise serializers.ValidationError("A1 does not hold warehouse stock.")
        return value
