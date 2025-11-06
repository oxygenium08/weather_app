from django.db import models


class WeatherQuery(models.Model):
    CITY_MAX = 128

    city = models.CharField(max_length=CITY_MAX)
    timestamp = models.DateTimeField(auto_now_add=True)
    temp = models.FloatField(null=True, blank=True)
    description = models.CharField(max_length=255, blank=True)
    unit = models.CharField(max_length=3, choices=(('C', 'Celsius'), ('F', 'Fahrenheit')), default='C')
    served_from_cache = models.BooleanField(default=False)
    client_ip = models.GenericIPAddressField(null=True, blank=True)

    class Meta:
        ordering = ['-timestamp']

    def __str__(self):
        return f"{self.city} @ {self.timestamp.isoformat()}"
