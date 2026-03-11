from datetime import timedelta

from django.db.models import Count
from django.utils import timezone
from rest_framework.permissions import IsAuthenticated
from rest_framework.response import Response
from rest_framework.views import APIView

from accounts.permissions import IsDispatcherOrAdmin
from .models import SecurityEvent
from .serializers import SecurityEventSerializer


class SecuritySummaryView(APIView):
    """安全审计汇总（管理员/调度员）"""

    permission_classes = [IsAuthenticated, IsDispatcherOrAdmin]

    def get(self, request):
        now = timezone.now()
        since_24h = now - timedelta(hours=24)
        since_7d = now - timedelta(days=7)

        qs_24h = SecurityEvent.objects.filter(created_at__gte=since_24h)
        qs_7d = SecurityEvent.objects.filter(created_at__gte=since_7d)
        # 区域调度员只看本区域相关事件（region_id 为空的记录管理员可见，调度员也可见本区）
        if getattr(request.user, "role", None) == "dispatcher" and hasattr(request.user, "dispatcher_profile"):
            rid = getattr(request.user.dispatcher_profile, "region_id", None)
            if rid:
                qs_24h = qs_24h.filter(region_id=rid)
                qs_7d = qs_7d.filter(region_id=rid)

        total_24h = qs_24h.count()
        forbidden_24h = qs_24h.filter(status_code=403).count()
        auth_failed_24h = qs_24h.filter(status_code=401).count()

        top_paths = (
            qs_24h.values("path", "status_code")
            .annotate(count=Count("id"))
            .order_by("-count")[:8]
        )

        # 近 7 天趋势（按天）
        by_day = (
            qs_7d.extra(select={"day": "DATE(created_at)"})
            .values("day")
            .annotate(count=Count("id"))
            .order_by("day")
        )

        return Response(
            {
                "total_24h": total_24h,
                "forbidden_24h": forbidden_24h,
                "auth_failed_24h": auth_failed_24h,
                "top_paths_24h": list(top_paths),
                "trend_7d": list(by_day),
            }
        )


class SecurityRecentEventsView(APIView):
    permission_classes = [IsAuthenticated, IsDispatcherOrAdmin]

    def get(self, request):
        limit = int(request.query_params.get("limit", 50))
        limit = max(1, min(limit, 200))
        qs = SecurityEvent.objects.select_related("user").all()
        if getattr(request.user, "role", None) == "dispatcher" and hasattr(request.user, "dispatcher_profile"):
            rid = getattr(request.user.dispatcher_profile, "region_id", None)
            if rid:
                qs = qs.filter(region_id=rid)
        qs = qs[:limit]
        return Response(SecurityEventSerializer(qs, many=True).data)

