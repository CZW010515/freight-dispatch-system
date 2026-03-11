from rest_framework import generics, status
from rest_framework.response import Response
from rest_framework.permissions import IsAuthenticated
from rest_framework.views import APIView

from orders.models import Order, OrderAssignment
from vehicles.models import Vehicle
from .models import Route, DispatchRecord
from .serializers import RouteSerializer, RouteListSerializer, DispatchRecordSerializer
from accounts.permissions import IsDispatcherOrAdmin, OrderRegionPermission


class AssignOrderView(APIView):
    """分配订单给车辆/司机"""
    permission_classes = [IsAuthenticated, IsDispatcherOrAdmin]

    def post(self, request):
        order_id = request.data.get('order_id')
        vehicle_id = request.data.get('vehicle_id')
        if not order_id or not vehicle_id:
            return Response({'detail': '缺少 order_id 或 vehicle_id'}, status=status.HTTP_400_BAD_REQUEST)
        try:
            order = Order.objects.select_related('region').get(pk=order_id)
            vehicle = Vehicle.objects.select_related('driver').get(pk=vehicle_id)
        except (Order.DoesNotExist, Vehicle.DoesNotExist):
            return Response({'detail': '订单或车辆不存在'}, status=status.HTTP_404_NOT_FOUND)
        # 区域权限校验
        perm = OrderRegionPermission()
        if not perm.has_object_permission(request, self, order):
            return Response({'detail': '无权限操作该区域订单'}, status=status.HTTP_403_FORBIDDEN)
        # 防指令劫持：车辆必须属于该订单区域（避免篡改 vehicle_id 指定外区车辆/司机）
        try:
            vehicle_region_id = getattr(getattr(vehicle, "driver", None), "region_id", None)
            order_region_id = getattr(order, "region_id", None)
            if order_region_id and vehicle_region_id != order_region_id:
                return Response({'detail': '车辆区域与订单区域不一致'}, status=status.HTTP_400_BAD_REQUEST)
        except Exception:
            return Response({'detail': '车辆区域校验失败'}, status=status.HTTP_400_BAD_REQUEST)
        if order.status != 'pending':
            return Response({'detail': '订单状态不允许分配'}, status=status.HTTP_400_BAD_REQUEST)
        if not vehicle.is_available:
            return Response({'detail': '车辆不可用'}, status=status.HTTP_400_BAD_REQUEST)
        assignment = OrderAssignment.objects.create(
            order=order, vehicle=vehicle, assigned_by=request.user, status='active'
        )
        order.status = 'assigned'
        order.save(update_fields=['status'])
        DispatchRecord.objects.create(
            order=order, vehicle=vehicle, dispatcher=request.user,
            action='assign', detail=f'分配至 {vehicle.plate_no}'
        )
        return Response({'id': assignment.id, 'order_id': order.id, 'vehicle_id': vehicle.id})


class RoutePlanView(APIView):
    """路线规划 - 保存途经点"""
    permission_classes = [IsAuthenticated, IsDispatcherOrAdmin]

    def post(self, request):
        order_id = request.data.get('order_id')
        waypoints = request.data.get('waypoints', [])
        distance_km = request.data.get('distance_km')
        estimated_hours = request.data.get('estimated_hours')
        if not order_id:
            return Response({'detail': '缺少 order_id'}, status=status.HTTP_400_BAD_REQUEST)
        try:
            order = Order.objects.get(pk=order_id)
        except Order.DoesNotExist:
            return Response({'detail': '订单不存在'}, status=status.HTTP_404_NOT_FOUND)
        perm = OrderRegionPermission()
        if not perm.has_object_permission(request, self, order):
            return Response({'detail': '无权限'}, status=status.HTTP_403_FORBIDDEN)
        route, _ = Route.objects.update_or_create(
            order=order,
            defaults={
                'waypoints': waypoints,
                'distance_km': distance_km,
                'estimated_hours': estimated_hours,
            }
        )
        return Response(RouteSerializer(route).data)


class RouteListView(generics.ListAPIView):
    """路线列表 - 已规划路线的订单"""
    permission_classes = [IsAuthenticated, IsDispatcherOrAdmin]
    serializer_class = RouteListSerializer
    queryset = Route.objects.select_related('order').order_by('-created_at')

    def get_queryset(self):
        qs = super().get_queryset()
        user = self.request.user
        if user.role == 'dispatcher' and hasattr(user, 'dispatcher_profile') and user.dispatcher_profile.region_id:
            qs = qs.filter(order__region_id=user.dispatcher_profile.region_id)
        return qs


class RouteDetailView(generics.RetrieveAPIView):
    permission_classes = [IsAuthenticated, IsDispatcherOrAdmin]
    serializer_class = RouteSerializer
    queryset = Route.objects.select_related('order').all()

    def get_queryset(self):
        qs = super().get_queryset()
        user = self.request.user
        if getattr(user, 'role', None) == 'dispatcher' and hasattr(user, 'dispatcher_profile'):
            rid = getattr(user.dispatcher_profile, 'region_id', None)
            if rid:
                qs = qs.filter(order__region_id=rid)
        return qs


class DispatchRecordListView(generics.ListAPIView):
    permission_classes = [IsAuthenticated, IsDispatcherOrAdmin]
    serializer_class = DispatchRecordSerializer
    queryset = DispatchRecord.objects.select_related('order', 'vehicle', 'dispatcher').order_by('-created_at')

    def get_queryset(self):
        qs = super().get_queryset()
        user = self.request.user
        if user.role == 'dispatcher' and hasattr(user, 'dispatcher_profile') and user.dispatcher_profile.region_id:
            qs = qs.filter(order__region_id=user.dispatcher_profile.region_id)
        return qs
