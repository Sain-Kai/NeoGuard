from rest_framework import serializers

class IncubatorPayloadSerializer(serializers.Serializer):
    temperature = serializers.FloatField(required=False, allow_null=True)
    humidity = serializers.FloatField(required=False, allow_null=True)
    gas = serializers.FloatField(required=False, allow_null=True)
    skin_temp = serializers.FloatField(required=False, allow_null=True)
    distress = serializers.BooleanField(required=False, default=False)
    cry_type = serializers.CharField(required=False, allow_blank=True, default="unknown")
