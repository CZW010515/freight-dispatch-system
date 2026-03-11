from django.conf import settings
from django.db import models


class SecurityEvent(models.Model):
    """安全审计事件：记录 401/403 等敏感访问与越权尝试。"""

    EVENT_CHOICES = (
        ("auth_failed", "认证失败"),
        ("forbidden", "越权/禁止访问"),
        ("location_anomaly", "位置异常(跳点/超速)"),
        ("arrival_tamper", "疑似伪造到达"),
    )

    event_type = models.CharField("事件类型", max_length=30, choices=EVENT_CHOICES)
    user = models.ForeignKey(
        settings.AUTH_USER_MODEL, on_delete=models.SET_NULL, null=True, blank=True, related_name="security_events"
    )
    role = models.CharField("角色", max_length=20, blank=True)
    region_id = models.IntegerField("区域ID", null=True, blank=True)
    method = models.CharField("HTTP方法", max_length=10, blank=True)
    path = models.CharField("路径", max_length=255)
    status_code = models.PositiveSmallIntegerField("状态码")
    detail = models.CharField("详情", max_length=500, blank=True)
    ip = models.CharField("IP", max_length=64, blank=True)
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        db_table = "security_events"
        verbose_name = "安全事件"
        verbose_name_plural = "安全事件"
        ordering = ["-created_at"]

