from django.contrib import admin
from .models import Order, OrderAssignment


@admin.register(Order)
class OrderAdmin(admin.ModelAdmin):
    list_display = ['order_no', 'origin', 'destination', 'status', 'priority', 'region', 'created_at']
    list_filter = ['status', 'priority', 'region']


@admin.register(OrderAssignment)
class OrderAssignmentAdmin(admin.ModelAdmin):
    list_display = ['order', 'vehicle', 'assigned_by', 'assigned_at', 'status']
