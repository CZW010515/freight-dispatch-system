from rest_framework import generics
from rest_framework.permissions import IsAuthenticated
from .models import Vehicle
from .serializers import VehicleSerializer, VehicleListSerializer
from accounts.permissions import IsDispatcherOrAdmin


class VehicleListView(generics.ListAPIView):
    """调度员/管理员：可用车辆列表"""
    permission_classes = [IsAuthenticated, IsDispatcherOrAdmin]
    serializer_class = VehicleListSerializer
    queryset = Vehicle.objects.filter(is_available=True).select_related('driver__user')

    def get_queryset(self):
        qs = super().get_queryset()
        user = self.request.user
        # 区域调度员：只能看到自己区域的车辆/司机
        if getattr(user, "role", None) == "dispatcher" and hasattr(user, "dispatcher_profile"):
            region_id = getattr(user.dispatcher_profile, "region_id", None)
            if region_id:
                qs = qs.filter(driver__region_id=region_id)
        return qs


class VehicleDetailView(generics.RetrieveAPIView):
    permission_classes = [IsAuthenticated, IsDispatcherOrAdmin]
    serializer_class = VehicleSerializer
    queryset = Vehicle.objects.select_related('driver__user').all()

    def get_queryset(self):
        qs = super().get_queryset()
        user = self.request.user
        if getattr(user, 'role', None) == 'dispatcher' and hasattr(user, 'dispatcher_profile'):
            rid = getattr(user.dispatcher_profile, 'region_id', None)
            if rid:
                qs = qs.filter(driver__region_id=rid)
        return qs


class DriverVehicleListView(generics.ListAPIView):
    """司机：自己的车辆"""
    permission_classes = [IsAuthenticated]
    serializer_class = VehicleSerializer

    def get_queryset(self):
        from accounts.models import Driver
        driver = Driver.objects.filter(user=self.request.user).first()
        if not driver:
            return Vehicle.objects.none()
        return Vehicle.objects.filter(driver=driver).select_related('driver__user')
