"""
位置上报记录
"""
from django.db import models
from vehicles.models import Vehicle


class LocationLog(models.Model):
    """司机位置上报记录"""
    vehicle = models.ForeignKey(Vehicle, on_delete=models.CASCADE, related_name='location_logs')
    lat = models.DecimalField('纬度', max_digits=10, decimal_places=7)
    lng = models.DecimalField('经度', max_digits=10, decimal_places=7)
    speed = models.DecimalField('速度(km/h)', max_digits=5, decimal_places=2, null=True, blank=True)
    is_arrived = models.BooleanField('是否已到达', default=False)
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        db_table = 'location_logs'
        verbose_name = '位置记录'
        verbose_name_plural = '位置记录'
        ordering = ['-created_at']
