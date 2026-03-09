from rest_framework import serializers
from .models import Vehicle


class VehicleSerializer(serializers.ModelSerializer):
    driver_name = serializers.CharField(source='driver.user.username', read_only=True)

    class Meta:
        model = Vehicle
        fields = ['id', 'plate_no', 'vehicle_type', 'capacity_kg', 'driver', 'driver_name', 'is_available', 'created_at']


class VehicleListSerializer(serializers.ModelSerializer):
    driver_name = serializers.CharField(source='driver.user.username', read_only=True)

    class Meta:
        model = Vehicle
        fields = ['id', 'plate_no', 'vehicle_type', 'driver_name', 'is_available']
