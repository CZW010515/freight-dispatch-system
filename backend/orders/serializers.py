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
    assigned_vehicle = serializers.SerializerMethodField()

    class Meta:
        model = Order
        fields = ['id', 'order_no', 'origin', 'destination', 'status', 'priority', 'region_name', 'assigned_vehicle', 'created_at']

    def get_assigned_vehicle(self, obj):
        # 使用 prefetch 的 active 分配（列表接口已 prefetch）
        a = next((x for x in obj.assignments.all() if x.status == 'active'), None)
        if not a or not getattr(a, 'vehicle', None):
            return ''
        plate = getattr(a.vehicle, 'plate_no', '')
        driver = getattr(a.vehicle, 'driver', None)
        if driver and getattr(driver, 'user', None):
            name = getattr(driver.user, 'username', '')
            return f'{plate} - {name}' if name else plate
        return plate


class OrderAssignmentSerializer(serializers.ModelSerializer):
    order = OrderListSerializer(read_only=True)
    vehicle = VehicleListSerializer(read_only=True)

    class Meta:
        model = OrderAssignment
        fields = ['id', 'order', 'vehicle', 'assigned_by', 'assigned_at', 'status']
