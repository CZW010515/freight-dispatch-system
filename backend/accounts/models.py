"""
用户、角色、调度员、司机模型
"""

from django.contrib.auth.models import AbstractUser
from django.db import models


class Region(models.Model):
    """区域 - 用于调度员权限隔离"""

    name = models.CharField("区域名称", max_length=50)
    code = models.CharField("区域编码", max_length=20, unique=True)
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        db_table = "regions"
        verbose_name = "区域"
        verbose_name_plural = "区域"

    def __str__(self):
        return self.name


class User(AbstractUser):
    """扩展用户模型 - 支持多角色"""

    ROLE_CHOICES = (
        ("admin", "管理员"),
        ("dispatcher", "调度员"),
        ("driver", "司机"),
    )
    role = models.CharField(
        "角色", max_length=20, choices=ROLE_CHOICES, default="driver"
    )
    phone = models.CharField("手机号", max_length=20, blank=True)

    class Meta:
        db_table = "users"
        verbose_name = "用户"
        verbose_name_plural = "用户"

    def __str__(self):
        return f"{self.username} ({self.get_role_display()})"

    @property
    def is_dispatcher(self):
        return self.role == "dispatcher"

    @property
    def is_driver(self):
        return self.role == "driver"

    @property
    def is_admin_role(self):
        return self.role == "admin"


class Dispatcher(models.Model):
    """调度员 - 关联用户与可管理区域"""

    user = models.OneToOneField(
        User, on_delete=models.CASCADE, related_name="dispatcher_profile"
    )
    region = models.ForeignKey(
        Region,
        on_delete=models.PROTECT,
        related_name="dispatchers",
        null=True,
        blank=True,
    )
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        db_table = "dispatchers"
        verbose_name = "调度员"
        verbose_name_plural = "调度员"

    def __str__(self):
        return (
            f'{self.user.username} - {self.region.name if self.region else "全部区域"}'
        )


class Driver(models.Model):
    """司机档案 - 关联用户"""

    user = models.OneToOneField(
        User, on_delete=models.CASCADE, related_name="driver_profile"
    )
    license_no = models.CharField("驾驶证号", max_length=50, blank=True)
    region = models.ForeignKey(
        Region, on_delete=models.SET_NULL, null=True, blank=True, related_name="drivers"
    )
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        db_table = "drivers"
        verbose_name = "司机"
        verbose_name_plural = "司机"

    def __str__(self):
        return f"{self.user.username}"
