from rest_framework import serializers
from .models import LocationLog
from vehicles.serializers import VehicleListSerializer


class LocationLogSerializer(serializers.ModelSerializer):
    vehicle = VehicleListSerializer(read_only=True)

    class Meta:
        model = LocationLog
        fields = ['id', 'vehicle', 'lat', 'lng', 'speed', 'is_arrived', 'created_at']


class LocationReportSerializer(serializers.ModelSerializer):
    order_id = serializers.IntegerField(required=False, allow_null=True)

    class Meta:
        model = LocationLog
        fields = ['lat', 'lng', 'speed', 'is_arrived', 'order_id']
