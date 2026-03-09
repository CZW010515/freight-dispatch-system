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


class VehicleDetailView(generics.RetrieveAPIView):
    permission_classes = [IsAuthenticated, IsDispatcherOrAdmin]
    serializer_class = VehicleSerializer
    queryset = Vehicle.objects.select_related('driver__user').all()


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
