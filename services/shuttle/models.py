from django.db import models


class Shuttle(models.Model):
    identifier = models.CharField(max_length=32, unique=True)
    status = models.CharField(max_length=32, default="idle")
    battery_percentage = models.PositiveSmallIntegerField(default=100)

    def __str__(self):
        return self.identifier
