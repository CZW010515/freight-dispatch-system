from django.contrib import admin
from .models import LocationLog


@admin.register(LocationLog)
class LocationLogAdmin(admin.ModelAdmin):
    list_display = ['vehicle', 'lat', 'lng', 'is_arrived', 'created_at']
