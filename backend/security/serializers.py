from rest_framework import serializers

from .models import SecurityEvent


class SecurityEventSerializer(serializers.ModelSerializer):
    username = serializers.CharField(source="user.username", read_only=True)

    class Meta:
        model = SecurityEvent
        fields = [
            "id",
            "event_type",
            "username",
            "role",
            "region_id",
            "method",
            "path",
            "status_code",
            "detail",
            "ip",
            "created_at",
        ]

