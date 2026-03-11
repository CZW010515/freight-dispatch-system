import uuid
from django.db.models import Prefetch
from rest_framework import generics, filters
from rest_framework.permissions import IsAuthenticated
from django_filters import rest_framework as django_filters

from .models import Order, OrderAssignment
from .serializers import OrderSerializer, OrderListSerializer
from accounts.permissions import IsDispatcherOrAdmin, OrderRegionPermission


class OrderFilter(filters.BaseFilterBackend):
    def filter_queryset(self, request, queryset, view):
        user = request.user
        if user.role == 'dispatcher' and hasattr(user, 'dispatcher_profile') and user.dispatcher_profile.region_id:
            queryset = queryset.filter(region_id=user.dispatcher_profile.region_id)
        if user.role == 'driver':
            queryset = queryset.filter(assignments__vehicle__driver__user=user).distinct()
        return queryset


class OrderListView(generics.ListCreateAPIView):
    permission_classes = [IsAuthenticated, IsDispatcherOrAdmin]
    filter_backends = [django_filters.DjangoFilterBackend, filters.SearchFilter, OrderFilter]
    filterset_fields = ['status', 'priority', 'region']
    search_fields = ['order_no', 'origin', 'destination']
    ordering_fields = ['created_at', 'priority']
    ordering = ['-created_at']

    def get_serializer_class(self):
        return OrderListSerializer if self.request.method == 'GET' else OrderSerializer

    def get_queryset(self):
        qs = Order.objects.select_related('region').prefetch_related(
            Prefetch('assignments', queryset=OrderAssignment.objects.filter(status='active').select_related('vehicle__driver__user'))
        )
        if self.request.user.role == 'driver':
            return qs.filter(assignments__vehicle__driver__user=self.request.user).distinct()
        if self.request.user.role == 'dispatcher' and hasattr(self.request.user, 'dispatcher_profile'):
            r = self.request.user.dispatcher_profile.region
            if r:
                qs = qs.filter(region=r)
        return qs

    def perform_create(self, serializer):
        order_no = f'FD{uuid.uuid4().hex[:12].upper()}'
        save_kw = {'order_no': order_no}
        # 区域调度员新建订单时默认归属本区域
        if self.request.user.role == 'dispatcher' and hasattr(self.request.user, 'dispatcher_profile'):
            r = getattr(self.request.user.dispatcher_profile, 'region', None)
            if r is not None:
                save_kw['region'] = r
        serializer.save(**save_kw)


class OrderDetailView(generics.RetrieveUpdateAPIView):
    serializer_class = OrderSerializer
    permission_classes = [IsAuthenticated, IsDispatcherOrAdmin, OrderRegionPermission]
    queryset = Order.objects.select_related('region').all()


class DriverOrderListView(generics.ListAPIView):
    """司机查看分配给自己的订单"""
    permission_classes = [IsAuthenticated]
    serializer_class = OrderListSerializer

    def get_queryset(self):
        from accounts.models import Driver
        driver = Driver.objects.filter(user=self.request.user).first()
        if not driver:
            return Order.objects.none()
        return (
            Order.objects.filter(
                assignments__vehicle__driver=driver,
                assignments__status='active'
            )
            .select_related('region')
            .prefetch_related(
                Prefetch('assignments', queryset=OrderAssignment.objects.filter(status='active').select_related('vehicle__driver__user'))
            )
            .distinct()
            .order_by('-created_at')
        )
