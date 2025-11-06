import pytest
from django.utils import timezone
from rest_framework.test import APIClient
from weatherTestApp.models import WeatherQuery
import datetime

@pytest.mark.django_db
def test_filter_and_pagination():
    client = APIClient()

    for i in range(15):
        WeatherQuery.objects.create(
            city=f"City{i%3}",
            temp=20+i,
            description="desc",
            unit="C",
            timestamp=timezone.now() - datetime.timedelta(days=i)
        )

    response = client.get("/api/history/?city=City1&per_page=10&page=1")
    data = response.json()
    assert all("City1" in q["city"] for q in data["results"])
    assert data["count"] >= 1

    # Проверка пагинации
    response2 = client.get("/api/history/?per_page=5&page=2")
    data2 = response2.json()
    assert data2["page"] == 2
    assert len(data2["results"]) <= 5
