"""
订单、分配记录模型
"""
from django.db import models
from accounts.models import User, Region
from vehicles.models import Vehicle


class Order(models.Model):
    """货运订单"""
    STATUS_CHOICES = (
        ('pending', '待分配'),
        ('assigned', '已分配'),
        ('in_transit', '运输中'),
        ('delivered', '已送达'),
        ('cancelled', '已取消'),
    )
    PRIORITY_CHOICES = (
        (1, '低'),
        (2, '普通'),
        (3, '高'),
    )
    order_no = models.CharField('订单号', max_length=50, unique=True)
    origin = models.CharField('发货地', max_length=200)
    destination = models.CharField('目的地', max_length=200)
    cargo_desc = models.CharField('货物描述', max_length=500, blank=True)
    weight_kg = models.DecimalField('重量(kg)', max_digits=10, decimal_places=2, null=True, blank=True)
    priority = models.PositiveSmallIntegerField('优先级', choices=PRIORITY_CHOICES, default=2)
    region = models.ForeignKey(Region, on_delete=models.PROTECT, related_name='orders', null=True, blank=True)
    status = models.CharField('状态', max_length=20, choices=STATUS_CHOICES, default='pending')
    freight_fee = models.DecimalField('运费(元)', max_digits=12, decimal_places=2, null=True, blank=True)
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        db_table = 'orders'
        verbose_name = '订单'
        verbose_name_plural = '订单'
        ordering = ['-created_at']

    def __str__(self):
        return f'{self.order_no} - {self.status}'


class OrderAssignment(models.Model):
    """订单分配记录"""
    order = models.ForeignKey(Order, on_delete=models.CASCADE, related_name='assignments')
    vehicle = models.ForeignKey(Vehicle, on_delete=models.PROTECT, related_name='order_assignments')
    assigned_by = models.ForeignKey(User, on_delete=models.SET_NULL, null=True, related_name='assignments_made')
    assigned_at = models.DateTimeField(auto_now_add=True)
    status = models.CharField('分配状态', max_length=20, default='active')  # active, rejected, completed

    class Meta:
        db_table = 'order_assignments'
        verbose_name = '订单分配'
        verbose_name_plural = '订单分配'
