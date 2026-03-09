"""基于角色的权限控制"""

from rest_framework import permissions


def _user_can_access_region(user, region):
    """用户是否可访问该区域"""
    if user.role == "admin":
        return True
    if user.role == "dispatcher" and hasattr(user, "dispatcher_profile"):
        dp = user.dispatcher_profile
        return dp.region_id is None or (region and dp.region_id == region.id)
    if user.role == "driver" and hasattr(user, "driver_profile"):
        return user.driver_profile.region_id == (region.id if region else None)
    return False


class IsDispatcherOrAdmin(permissions.BasePermission):
    def has_permission(self, request, view):
        return request.user.is_authenticated and request.user.role in (
            "dispatcher",
            "admin",
        )


class IsDriverOrAdmin(permissions.BasePermission):
    def has_permission(self, request, view):
        return request.user.is_authenticated and request.user.role in (
            "driver",
            "admin",
        )


class IsAdmin(permissions.BasePermission):
    def has_permission(self, request, view):
        return request.user.is_authenticated and request.user.role == "admin"


class OrderRegionPermission(permissions.BasePermission):
    """订单区域权限：调度员只能操作本区域"""

    def has_object_permission(self, request, view, obj):
        order = obj if hasattr(obj, "region") else getattr(obj, "order", obj)
        region = getattr(order, "region", None)
        return _user_can_access_region(request.user, region)
