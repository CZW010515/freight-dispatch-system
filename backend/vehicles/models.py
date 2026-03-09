"""
车辆、司机档案
"""
from django.db import models
from accounts.models import User, Driver


class Vehicle(models.Model):
    """车辆"""
    VEHICLE_TYPE_CHOICES = (
        ('truck', '货车'),
        ('van', '厢式车'),
        ('trailer', '拖挂车'),
    )
    plate_no = models.CharField('车牌号', max_length=20, unique=True)
    vehicle_type = models.CharField('车型', max_length=20, choices=VEHICLE_TYPE_CHOICES, default='truck')
    capacity_kg = models.DecimalField('载重(kg)', max_digits=10, decimal_places=2, null=True, blank=True)
    driver = models.ForeignKey(Driver, on_delete=models.SET_NULL, null=True, blank=True, related_name='vehicles')
    is_available = models.BooleanField('是否可用', default=True)
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        db_table = 'vehicles'
        verbose_name = '车辆'
        verbose_name_plural = '车辆'

    def __str__(self):
        return f'{self.plate_no}'
