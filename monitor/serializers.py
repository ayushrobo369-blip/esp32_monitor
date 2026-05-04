from rest_framework import serializers
from .models import PowerReading, CameraSnapshot

class PowerReadingSerializer(serializers.ModelSerializer):
    class Meta:
        model  = PowerReading
        fields = '__all__'

class CameraSnapshotSerializer(serializers.ModelSerializer):
    class Meta:
        model  = CameraSnapshot
        fields = '__all__'