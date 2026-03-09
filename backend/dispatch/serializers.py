from rest_framework import serializers
from .models import Route, DispatchRecord
from orders.serializers import OrderListSerializer
from vehicles.serializers import VehicleListSerializer


class RouteListSerializer(serializers.ModelSerializer):
    order = OrderListSerializer(read_only=True)

    class Meta:
        model = Route
        fields = ['id', 'order', 'distance_km', 'estimated_hours', 'created_at']


class RouteSerializer(serializers.ModelSerializer):
    class Meta:
        model = Route
        fields = ['id', 'order', 'waypoints', 'distance_km', 'estimated_hours', 'created_at']


class DispatchRecordSerializer(serializers.ModelSerializer):
    order = OrderListSerializer(read_only=True)
    vehicle = VehicleListSerializer(read_only=True)

    class Meta:
        model = DispatchRecord
        fields = ['id', 'order', 'vehicle', 'dispatcher', 'action', 'detail', 'created_at']
