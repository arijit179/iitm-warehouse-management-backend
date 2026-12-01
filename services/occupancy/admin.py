from django.contrib import admin

from services.occupancy.models import OccupancySnapshot


@admin.register(OccupancySnapshot)
class OccupancySnapshotAdmin(admin.ModelAdmin):
    list_display = ("day", "occupied", "free", "is_synthetic")
