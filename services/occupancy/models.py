from django.db import models


class OccupancySnapshot(models.Model):
    """End-of-day occupied/free counts for the 24 storage locations."""

    day = models.DateField(unique=True)
    occupied = models.PositiveSmallIntegerField()
    free = models.PositiveSmallIntegerField()
    is_synthetic = models.BooleanField(default=True)

    class Meta:
        ordering = ["day"]

    def __str__(self):
        return f"{self.day}: {self.occupied} occupied"
