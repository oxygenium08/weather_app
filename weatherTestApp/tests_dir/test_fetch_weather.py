import pytest
from django.core.cache import cache
from unittest import mock
from weatherTestApp.services import get_weather

@pytest.mark.django_db
def test_cache_reuse_and_fresh_fetch():
    city = "TestCity"
    unit = "C"

    cache.clear()

    with mock.patch("weatherTestApp.services._fetch_from_api") as mock_api:
        mock_api.return_value = ({"main": {"temp": 25}, "weather": [{"description": "sunny"}]}, 0.123)

        data1, from_cache1, latency1 = get_weather(city, unit)
        assert from_cache1 is False
        assert data1["main"]["temp"] == 25

        data2, from_cache2, latency2 = get_weather(city, unit)
        assert from_cache2 is True
        assert data2["main"]["temp"] == 25

        assert mock_api.call_count == 1
