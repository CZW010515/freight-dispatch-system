from rest_framework import generics, status
from rest_framework.response import Response
from rest_framework.permissions import IsAuthenticated
from rest_framework.views import APIView

from accounts.models import Driver
from dispatch.models import DispatchRecord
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
        data = dict(ser.validated_data)
        order_id = data.pop('order_id', None)

        # 必须绑定到司机的“有效任务”（用于防止随意伪造到达）
        from orders.models import Order, OrderAssignment

        active_qs = (
            OrderAssignment.objects
            .select_related('order')
            .filter(vehicle=vehicle, status='active')
            .order_by('-assigned_at')
        )
        if order_id:
            active_qs = active_qs.filter(order_id=order_id)

        assignment = active_qs.first()
        if not assignment:
            return Response({'detail': '未找到与该车辆关联的有效订单，请先确认分配关系'}, status=status.HTTP_400_BAD_REQUEST)

        order: Order = assignment.order

        def audit(event_type: str, detail: str, status_code: int = 200):
            """写入安全审计明细（不影响主流程）"""
            try:
                from security.models import SecurityEvent

                user = getattr(request, "user", None)
                role = getattr(user, "role", "") if getattr(user, "is_authenticated", False) else ""
                region_id = getattr(driver, "region_id", None)
                ip = request.META.get("HTTP_X_FORWARDED_FOR") or request.META.get("REMOTE_ADDR") or ""
                SecurityEvent.objects.create(
                    event_type=event_type,
                    user=user,
                    role=role,
                    region_id=region_id,
                    method=getattr(request, "method", ""),
                    path=(getattr(request, "path", "") or "")[:255],
                    status_code=status_code,
                    detail=(detail or "")[:500],
                    ip=ip[:64],
                )
            except Exception:
                return

        # 异常检测：跳点/超速（基于上一条位置）
        try:
            prev = LocationLog.objects.filter(vehicle=vehicle).order_by('-created_at').first()
            if prev:
                from math import radians, sin, cos, asin, sqrt
                from django.utils import timezone

                def haversine_km(lat1, lng1, lat2, lng2):
                    R = 6371.0
                    dlat = radians(lat2 - lat1)
                    dlng = radians(lng2 - lng1)
                    a = sin(dlat / 2) ** 2 + cos(radians(lat1)) * cos(radians(lat2)) * sin(dlng / 2) ** 2
                    return 2 * R * asin(sqrt(a))

                lat1 = float(prev.lat)
                lng1 = float(prev.lng)
                lat2 = float(data.get('lat'))
                lng2 = float(data.get('lng'))
                dist_km = haversine_km(lat1, lng1, lat2, lng2)
                dt_sec = max(1.0, (timezone.now() - prev.created_at).total_seconds())
                speed_kmh_calc = dist_km / (dt_sec / 3600.0)
                if speed_kmh_calc > 160:
                    # 记录异常：不阻断上报，但强制不允许“到达”
                    data['is_arrived'] = False
                    audit(
                        "location_anomaly",
                        f"超速/跳点疑似异常：calc_speed={speed_kmh_calc:.1f}km/h, dist={dist_km:.2f}km, dt={dt_sec:.0f}s, vehicle={getattr(vehicle,'plate_no','')}",
                    )
        except Exception:
            pass

        # 到达判定：仅在存在路线且接近终点时才允许 is_arrived=True
        want_arrived = bool(data.get('is_arrived'))
        if want_arrived:
            try:
                route = getattr(order, 'route', None)
                waypoints = getattr(route, 'waypoints', None) if route else None
                if not (isinstance(waypoints, list) and len(waypoints) >= 2):
                    data['is_arrived'] = False
                    audit(
                        "arrival_tamper",
                        f"尝试到达但订单无有效路线：order_id={order.id}, vehicle={getattr(vehicle,'plate_no','')}",
                    )
                else:
                    end = waypoints[-1]
                    end_lat = float(end.get('lat'))
                    end_lng = float(end.get('lng'))
                    from math import radians, sin, cos, asin, sqrt

                    def haversine_km(lat1, lng1, lat2, lng2):
                        R = 6371.0
                        dlat = radians(lat2 - lat1)
                        dlng = radians(lng2 - lng1)
                        a = sin(dlat / 2) ** 2 + cos(radians(lat1)) * cos(radians(lat2)) * sin(dlng / 2) ** 2
                        return 2 * R * asin(sqrt(a))

                    dist_to_end = haversine_km(float(data.get('lat')), float(data.get('lng')), end_lat, end_lng)
                    if dist_to_end > 1.0:  # 1km 阈值
                        data['is_arrived'] = False
                        audit(
                            "arrival_tamper",
                            f"尝试伪造到达：dist_to_end={dist_to_end:.2f}km (>1km), order_id={order.id}, vehicle={getattr(vehicle,'plate_no','')}",
                        )
            except Exception:
                data['is_arrived'] = False
                audit(
                    "arrival_tamper",
                    f"尝试到达但校验异常：order_id={order.id}, vehicle={getattr(vehicle,'plate_no','')}",
                )

        log = LocationLog.objects.create(vehicle=vehicle, **data)

        # 若服务端判定到达，则更新订单状态并写调度记录（用于审计与结算依据）
        try:
            if log.is_arrived and order.status != 'delivered':
                order.status = 'delivered'
                order.save(update_fields=['status'])
                DispatchRecord.objects.create(
                    order=order,
                    vehicle=vehicle,
                    dispatcher=request.user,
                    action='update_status',
                    detail='司机上报到达（服务端校验通过）'
                )
        except Exception:
            pass

        return Response({'id': log.id, 'created_at': log.created_at, 'is_arrived': log.is_arrived})


class LocationLatestView(APIView):
    """获取各车辆最新位置（调度员/管理员），每车一条最近记录，不限制时间范围"""
    permission_classes = [IsAuthenticated, IsDispatcherOrAdmin]

    def get(self, request):
        # 每辆车只取最新一条，不按时间过滤，初始化数据与历史上报都会显示
        seen = set()
        results = []
        qs = LocationLog.objects.select_related('vehicle__driver__user').order_by('-created_at')
        # 调度员按区域隔离：仅返回本区域车辆位置（管理员不限制）
        try:
            user = request.user
            if getattr(user, 'role', '') == 'dispatcher' and hasattr(user, 'dispatcher_profile'):
                rid = user.dispatcher_profile.region_id
                if rid:
                    qs = qs.filter(vehicle__driver__region_id=rid)
        except Exception:
            pass
        for log in qs:
            if log.vehicle_id not in seen:
                seen.add(log.vehicle_id)
                try:
                    results.append(LocationLogSerializer(log).data)
                except Exception:
                    continue  # 单条失败则跳过，避免整接口 500
        return Response(results)


class LocationHistoryView(generics.ListAPIView):
    """某车辆的位置历史（调度员仅限本区域车辆）"""
    permission_classes = [IsAuthenticated, IsDispatcherOrAdmin]
    serializer_class = LocationLogSerializer

    def get_queryset(self):
        vid = self.kwargs.get('vehicle_id')
        qs = LocationLog.objects.filter(vehicle_id=vid).select_related('vehicle__driver').order_by('-created_at')[:100]
        user = self.request.user
        if getattr(user, 'role', None) == 'dispatcher' and hasattr(user, 'dispatcher_profile'):
            rid = getattr(user.dispatcher_profile, 'region_id', None)
            if rid:
                qs = qs.filter(vehicle__driver__region_id=rid)
        return qs


class LocationRecentView(generics.ListAPIView):
    """最近位置轨迹（调度员仅限本区域）"""
    permission_classes = [IsAuthenticated, IsDispatcherOrAdmin]
    serializer_class = LocationLogSerializer

    def get_queryset(self):
        limit = int(self.request.query_params.get('limit', 500))
        limit = max(50, min(limit, 2000))
        qs = LocationLog.objects.select_related('vehicle__driver__user').order_by('-created_at')
        user = self.request.user
        if getattr(user, 'role', None) == 'dispatcher' and hasattr(user, 'dispatcher_profile'):
            rid = getattr(user.dispatcher_profile, 'region_id', None)
            if rid:
                qs = qs.filter(vehicle__driver__region_id=rid)
        return qs[:limit]
