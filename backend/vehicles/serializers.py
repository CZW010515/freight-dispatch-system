from rest_framework import serializers
from .models import Vehicle


class VehicleSerializer(serializers.ModelSerializer):
    driver_name = serializers.CharField(source='driver.user.username', read_only=True)

    class Meta:
        model = Vehicle
        fields = ['id', 'plate_no', 'vehicle_type', 'capacity_kg', 'driver', 'driver_name', 'is_available', 'created_at']


class VehicleListSerializer(serializers.ModelSerializer):
    driver_name = serializers.SerializerMethodField()

    class Meta:
        model = Vehicle
        fields = ['id', 'plate_no', 'vehicle_type', 'driver_name', 'is_available']

    def get_driver_name(self, obj):
        driver = getattr(obj, 'driver', None)
        if not driver:
            return ''
        user = getattr(driver, 'user', None)
        return getattr(user, 'username', '') if user else ''
