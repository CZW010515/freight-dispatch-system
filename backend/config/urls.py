"""
URL configuration for freight dispatch system.
"""
from django.contrib import admin
from django.urls import path, include

urlpatterns = [
    path('admin/', admin.site.urls),
    path('api/auth/', include('accounts.urls')),
    path('api/orders/', include('orders.urls')),
    path('api/vehicles/', include('vehicles.urls')),
    path('api/dispatch/', include('dispatch.urls')),
    path('api/locations/', include('locations.urls')),
    path('api/security/', include('security.urls')),
]
