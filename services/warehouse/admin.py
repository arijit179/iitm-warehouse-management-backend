from django.contrib import admin

from services.warehouse.models import Location, Pallet


@admin.register(Location)
class LocationAdmin(admin.ModelAdmin):
    list_display = ("code", "kind")


@admin.register(Pallet)
class PalletAdmin(admin.ModelAdmin):
    list_display = ("pallet_number", "barcode", "item_name", "status", "location")
