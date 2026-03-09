from rest_framework import generics, status
from rest_framework.response import Response
from rest_framework.permissions import IsAuthenticated
from rest_framework.views import APIView
from django.utils import timezone
from datetime import timedelta

from accounts.models import Driver
from .models import LocationLog
from .serializers import LocationLogSerializer, LocationReportSerializer
from accounts.permissions import IsDispatcherOrAdmin, IsDriverOrAdmin


class LocationReportView(APIView):
    """司机上报位置"""
    permission_classes = [IsAuthenticated, IsDriverOrAdmin]

    def post(self, request):
        if request.user.role != 'driver':
            return Response({'detail': '仅司机可上报位置'}, status=status.HTTP_403_FORBIDDEN)
        driver = Driver.objects.filter(user=request.user).first()
        if not driver:
            return Response({'detail': '司机档案不存在'}, status=status.HTTP_400_BAD_REQUEST)
        vehicle = driver.vehicles.first()
        if not vehicle:
            return Response({'detail': '无关联车辆'}, status=status.HTTP_400_BAD_REQUEST)
        ser = LocationReportSerializer(data=request.data)
        ser.is_valid(raise_exception=True)
        log = LocationLog.objects.create(vehicle=vehicle, **ser.validated_data)
        return Response({'id': log.id, 'created_at': log.created_at})


class LocationLatestView(APIView):
    """获取各车辆最新位置（调度员/管理员）"""
    permission_classes = [IsAuthenticated, IsDispatcherOrAdmin]

    def get(self, request):
        since = request.query_params.get('since')  # 可选：仅返回该时间之后
        qs = LocationLog.objects.filter(
            created_at__gte=timezone.now() - timedelta(hours=24)
        ).select_related('vehicle__driver__user').order_by('-created_at')
        seen = set()
        results = []
        for log in qs:
            if log.vehicle_id not in seen:
                seen.add(log.vehicle_id)
                results.append(LocationLogSerializer(log).data)
        return Response(results)


class LocationHistoryView(generics.ListAPIView):
    """某车辆的位置历史"""
    permission_classes = [IsAuthenticated, IsDispatcherOrAdmin]
    serializer_class = LocationLogSerializer

    def get_queryset(self):
        vid = self.kwargs.get('vehicle_id')
        return LocationLog.objects.filter(vehicle_id=vid).select_related('vehicle').order_by('-created_at')[:100]


class LocationRecentView(generics.ListAPIView):
    """最近位置轨迹（用于异常检测可视化）"""
    permission_classes = [IsAuthenticated, IsDispatcherOrAdmin]
    serializer_class = LocationLogSerializer

    def get_queryset(self):
        limit = int(self.request.query_params.get('limit', 500))
        limit = max(50, min(limit, 2000))
        return (
            LocationLog.objects.select_related('vehicle__driver__user')
            .all()
            .order_by('-created_at')[:limit]
        )
