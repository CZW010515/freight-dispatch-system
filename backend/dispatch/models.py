"""
路线、调度记录
"""
from django.db import models
from accounts.models import User
from orders.models import Order
from vehicles.models import Vehicle


class Route(models.Model):
    """路线规划"""
    order = models.OneToOneField(Order, on_delete=models.CASCADE, related_name='route')
    waypoints = models.JSONField('途经点', default=list)  # [{"lat": 39.9, "lng": 116.4}, ...]
    distance_km = models.DecimalField('距离(km)', max_digits=10, decimal_places=2, null=True, blank=True)
    estimated_hours = models.DecimalField('预计时长(小时)', max_digits=5, decimal_places=2, null=True, blank=True)
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        db_table = 'routes'
        verbose_name = '路线'
        verbose_name_plural = '路线'


class DispatchRecord(models.Model):
    """调度记录 - 用于查询与审计"""
    order = models.ForeignKey(Order, on_delete=models.CASCADE, related_name='dispatch_records')
    vehicle = models.ForeignKey(Vehicle, on_delete=models.SET_NULL, null=True, related_name='dispatch_records')
    dispatcher = models.ForeignKey(User, on_delete=models.SET_NULL, null=True, related_name='dispatch_records')
    action = models.CharField('操作', max_length=50)  # assign, cancel, update_status
    detail = models.TextField('详情', blank=True)
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        db_table = 'dispatch_records'
        verbose_name = '调度记录'
        verbose_name_plural = '调度记录'
        ordering = ['-created_at']
