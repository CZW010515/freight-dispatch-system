from django.contrib import admin
from django.contrib.auth.admin import UserAdmin as BaseUserAdmin
from .models import User, Region, Dispatcher, Driver


@admin.register(User)
class UserAdmin(BaseUserAdmin):
    list_display = ['username', 'role', 'phone', 'is_active', 'date_joined']
    list_filter = ['role', 'is_active']
    fieldsets = BaseUserAdmin.fieldsets + (
        ('扩展', {'fields': ('role', 'phone')}),
    )


@admin.register(Region)
class RegionAdmin(admin.ModelAdmin):
    list_display = ['name', 'code']


@admin.register(Dispatcher)
class DispatcherAdmin(admin.ModelAdmin):
    list_display = ['user', 'region']


@admin.register(Driver)
class DriverAdmin(admin.ModelAdmin):
    list_display = ['user', 'license_no', 'region']
