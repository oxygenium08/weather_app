from time import localtime

from rest_framework import serializers
from .models import WeatherQuery


class WeatherQuerySerializer(serializers.ModelSerializer):
    class Meta:
        model = WeatherQuery
        fields = ["city", "temp", "description", "unit", "served_from_cache", "timestamp"]
