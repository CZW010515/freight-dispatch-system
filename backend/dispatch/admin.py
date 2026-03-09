from django.contrib import admin
from .models import Route, DispatchRecord


@admin.register(Route)
class RouteAdmin(admin.ModelAdmin):
    list_display = ['order', 'distance_km', 'estimated_hours']


@admin.register(DispatchRecord)
class DispatchRecordAdmin(admin.ModelAdmin):
    list_display = ['order', 'vehicle', 'dispatcher', 'action', 'created_at']
