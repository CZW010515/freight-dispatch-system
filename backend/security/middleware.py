from __future__ import annotations

from typing import Any

from django.utils.deprecation import MiddlewareMixin


class SecurityAuditMiddleware(MiddlewareMixin):
    """
    记录 401/403（认证失败/越权）到数据库，供前端仪表盘做安全可视化。
    """

    def process_response(self, request, response):
        try:
            status_code = getattr(response, "status_code", 200)
            if status_code not in (401, 403):
                return response

            # 只记录 API 请求，避免把静态资源/管理后台噪声写入
            path = getattr(request, "path", "") or ""
            if not path.startswith("/api/"):
                return response

            from security.models import SecurityEvent

            user = getattr(request, "user", None)
            is_auth = bool(getattr(user, "is_authenticated", False))
            role = getattr(user, "role", "") if is_auth else ""
            region_id = None
            if is_auth:
                # 尽量补全 region_id（调度员/司机）
                try:
                    if role == "dispatcher" and hasattr(user, "dispatcher_profile"):
                        region_id = user.dispatcher_profile.region_id
                    elif role == "driver" and hasattr(user, "driver_profile"):
                        region_id = user.driver_profile.region_id
                except Exception:
                    region_id = None

            # 尝试从 DRF Response 中拿 detail
            detail = ""
            try:
                data: Any = getattr(response, "data", None)
                if isinstance(data, dict) and isinstance(data.get("detail"), str):
                    detail = data["detail"]
            except Exception:
                detail = ""

            ip = request.META.get("HTTP_X_FORWARDED_FOR") or request.META.get("REMOTE_ADDR") or ""
            event_type = "auth_failed" if status_code == 401 else "forbidden"

            SecurityEvent.objects.create(
                event_type=event_type,
                user=user if is_auth else None,
                role=role,
                region_id=region_id,
                method=getattr(request, "method", ""),
                path=path[:255],
                status_code=status_code,
                detail=detail[:500],
                ip=ip[:64],
            )
        except Exception:
            # 审计不能影响主流程
            return response

        return response

