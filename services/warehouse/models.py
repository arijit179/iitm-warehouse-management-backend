from django.db import models
from django.utils import timezone


class Location(models.Model):
    class Kind(models.TextChoices):
        TRANSFER = "transfer", "Transfer point"
        STORAGE = "storage", "Storage"

    code = models.CharField(max_length=2, unique=True)
    column = models.CharField(max_length=1)
    row = models.PositiveSmallIntegerField()
    kind = models.CharField(max_length=16, choices=Kind.choices)

    class Meta:
        ordering = ["column", "row"]

    def __str__(self):
        return self.code

    @property
    def is_transfer(self):
        return self.kind == self.Kind.TRANSFER


class Pallet(models.Model):
    class Status(models.TextChoices):
        IN_STOCK = "in_stock", "In stock"
        UNLOADED = "unloaded", "Unloaded"

    pallet_number = models.CharField(max_length=32)
    barcode = models.CharField(max_length=64)
    item_name = models.CharField(max_length=120)
    quantity = models.PositiveIntegerField()
    status = models.CharField(max_length=16, choices=Status.choices, default=Status.IN_STOCK)
    location = models.OneToOneField(
        Location,
        related_name="pallet",
        on_delete=models.PROTECT,
        null=True,
        blank=True,
    )
    loaded_at = models.DateTimeField(default=timezone.now)
    unloaded_at = models.DateTimeField(null=True, blank=True)

    class Meta:
        ordering = ["pallet_number"]

    def __str__(self):
        return self.pallet_number
