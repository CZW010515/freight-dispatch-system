from rest_framework import generics, status
from rest_framework.response import Response
from rest_framework.permissions import IsAuthenticated
from rest_framework.views import APIView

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
    """获取各车辆最新位置（调度员/管理员），每车一条最近记录，不限制时间范围"""
    permission_classes = [IsAuthenticated, IsDispatcherOrAdmin]

    def get(self, request):
        # 每辆车只取最新一条，不按时间过滤，初始化数据与历史上报都会显示
        seen = set()
        results = []
        qs = LocationLog.objects.select_related('vehicle__driver__user').order_by('-created_at')
        for log in qs:
            if log.vehicle_id not in seen:
                seen.add(log.vehicle_id)
                try:
                    results.append(LocationLogSerializer(log).data)
                except Exception:
                    continue  # 单条失败则跳过，避免整接口 500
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
