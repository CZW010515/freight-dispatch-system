from rest_framework import serializers
from .models import Order, OrderAssignment
from accounts.serializers import RegionSerializer
from vehicles.serializers import VehicleListSerializer


class OrderSerializer(serializers.ModelSerializer):
    region_name = serializers.CharField(source='region.name', read_only=True)

    class Meta:
        model = Order
        fields = [
            'id', 'order_no', 'origin', 'destination', 'cargo_desc',
            'weight_kg', 'priority', 'region', 'region_name', 'status',
            'freight_fee', 'created_at', 'updated_at'
        ]
        read_only_fields = ['order_no', 'created_at', 'updated_at']


class OrderListSerializer(serializers.ModelSerializer):
    region_name = serializers.CharField(source='region.name', read_only=True)

    class Meta:
        model = Order
        fields = ['id', 'order_no', 'origin', 'destination', 'status', 'priority', 'region_name', 'created_at']


class OrderAssignmentSerializer(serializers.ModelSerializer):
    order = OrderListSerializer(read_only=True)
    vehicle = VehicleListSerializer(read_only=True)

    class Meta:
        model = OrderAssignment
        fields = ['id', 'order', 'vehicle', 'assigned_by', 'assigned_at', 'status']
