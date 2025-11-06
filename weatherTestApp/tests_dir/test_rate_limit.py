import pytest
from rest_framework.test import APIClient
from weatherTestApp.models import WeatherQuery

@pytest.mark.django_db
def test_rate_limit_blocks_db_writes():
    client = APIClient()
    url = "/api/fetch/"
    city = "TestCity"

    for _ in range(31):
        response = client.post(url, {"city": city}, format="json")

    assert response.status_code == 429

    assert WeatherQuery.objects.filter(city=city).count() <= 30
