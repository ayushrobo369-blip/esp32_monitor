from django.db import models

class PowerReading(models.Model):
    timestamp   = models.DateTimeField(auto_now_add=True)
    voltage     = models.FloatField(null=True, blank=True)
    current     = models.FloatField(null=True, blank=True)
    power       = models.FloatField(null=True, blank=True)
    energy      = models.FloatField(null=True, blank=True)
    frequency   = models.FloatField(null=True, blank=True)
    pf          = models.FloatField(null=True, blank=True)
    cut_count   = models.IntegerField(default=0)
    relay_on    = models.BooleanField(default=False)
    has_error   = models.BooleanField(default=False)

    class Meta:
        ordering = ['-timestamp']

    def __str__(self):
        return f"{self.timestamp:%Y-%m-%d %H:%M:%S} | {self.voltage}V {self.power}W"


class CameraSnapshot(models.Model):
    timestamp = models.DateTimeField(auto_now_add=True)
    image     = models.ImageField(upload_to='snapshots/%Y/%m/%d/')

    class Meta:
        ordering = ['-timestamp']

    def __str__(self):
        return f"Snapshot @ {self.timestamp:%Y-%m-%d %H:%M:%S}"