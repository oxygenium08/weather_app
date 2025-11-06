import json

import requests, logging
from django.core.cache import cache
from django.conf import settings
import time

OWM_URL = 'https://api.openweathermap.org/data/2.5/weather'
CACHE_LIFETIME = 300


def _fetch_from_api(city: str, unit: str):
    params = {
        'q': city,
        'appid': settings.OPENWEATHER_API_KEY,
        'units': 'metric' if unit == 'C' else 'imperial'
    }

    start = time.time()
    try:
        r = requests.get(OWM_URL, params=params, timeout=5)
        latency = round(time.time() - start, 3)

        r.raise_for_status()
        return r.json(), latency
    except requests.exceptions.RequestException as e:
        latency = round(time.time() - start, 3)
        raise


def get_weather(city: str, unit: str):
    key = f"weather:{city.strip().lower()}:{unit}"

    cached = cache.get(key)
    if cached:
        return cached['data'], True, cached.get('latency', 0)

    data, latency = _fetch_from_api(city, unit)
    cache.set(key, {'data': data, 'latency': latency}, CACHE_LIFETIME)
    return data, False, latency
