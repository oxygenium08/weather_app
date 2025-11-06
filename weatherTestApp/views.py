import datetime
import json
import time
import requests
from django.conf import settings
from django.db import connection
from django.utils.dateparse import parse_date
from django.utils.timezone import make_aware
from rest_framework.views import APIView
from rest_framework.response import Response
from rest_framework import status, generics
from django.shortcuts import render
from .models import WeatherQuery
from .serializers import WeatherQuerySerializer
from .services import get_weather
from django.core.paginator import Paginator
from django.http import StreamingHttpResponse


class IndexView(APIView):
    def get(self, request):
        return render(request, 'weatherTestApp/index.html')


class FetchWeatherView(APIView):
    throttle_scope = 'ip'

    def post(self, request):
        city = request.data.get('city')
        unit = request.data.get('unit', 'C').upper()

        if not city:
            return Response({'detail': 'city required'}, status=status.HTTP_400_BAD_REQUEST)


        try:
            data, from_cache, latency = get_weather(city, unit)
        except Exception as e:
            return Response({'detail': 'failed to fetch weather'}, status=status.HTTP_502_BAD_GATEWAY)

        main = data.get('main', {})
        weather = data.get('weather') or []
        description = weather[0].get('description') if weather else ''
        temp = main.get('temp')

        wq = WeatherQuery.objects.create(
            city=city,
            temp=temp,
            description=description,
            unit=unit,
            served_from_cache=bool(from_cache)
        )

        serializer = WeatherQuerySerializer(wq)
        result = serializer.data
        result['served_from_cache'] = wq.served_from_cache
        result['api_latency'] = latency
        return Response(result, status=status.HTTP_201_CREATED)


class QueryHistoryView(APIView):


    def get(self, request):
        qs = WeatherQuery.objects.all()
        city_q = request.GET.get('city')
        date_from = request.GET.get('from')
        date_to = request.GET.get('to')

        if city_q:
            qs = qs.filter(city__icontains=city_q.strip())
        if date_from:
            dt_from = parse_date(date_from)
            if dt_from:
                dt_from = make_aware(datetime.datetime.combine(dt_from, datetime.time.min))
                qs = qs.filter(timestamp__gte=dt_from)
        if date_to:
            dt_to = parse_date(date_to)
            if dt_to:
                dt_to = make_aware(datetime.datetime.combine(dt_to, datetime.time.max))
                qs = qs.filter(timestamp__lte=dt_to)

        page = int(request.GET.get('page', 1))
        per = int(request.GET.get('per_page', 10))
        paginator = Paginator(qs, per)
        page_obj = paginator.get_page(page)

        serializer = WeatherQuerySerializer(page_obj.object_list, many=True)
        return Response({
            'count': paginator.count,
            'num_pages': paginator.num_pages,
            'page': page_obj.number,
            'results': serializer.data
        })

class ExportCSVView(APIView):
    def get(self, request):
        qs = WeatherQuery.objects.all()
        city_q = request.GET.get('city')
        date_from = request.GET.get('from')
        date_to = request.GET.get('to')

        if city_q:
            qs = qs.filter(city__icontains=city_q)
        if date_from:
            qs = qs.filter(timestamp__gte=date_from)
        if date_to:
            qs = qs.filter(timestamp__lte=date_to)

        def stream():
            header = ['id', 'city', 'timestamp', 'temp', 'description', 'unit', 'served_from_cache']
            yield ','.join(header) + '\n'
            for row in qs.order_by('-timestamp').iterator():
                yield ','.join([
                    str(row.id),
                    f'"{row.city}"',
                    row.timestamp.isoformat(),
                    str(row.temp),
                    f'"{row.description}"',
                    row.unit,
                    str(row.served_from_cache)
                ]) + '\n'

        resp = StreamingHttpResponse(stream(), content_type='text/csv')
        resp['Content-Disposition'] = 'attachment; filename="queries.csv"'
        return resp

class HealthCheckView(APIView):

    def get(self, request):
        result = {
            "database": "unknown",
            "external_api": "unknown",
            "timestamp": time.strftime("%Y-%m-%d %H:%M:%S"),
        }


        try:
            with connection.cursor() as cursor:
                cursor.execute("SELECT 1;")
                cursor.fetchone()
            result["database"] = "ok"
        except Exception as e:
            result["database"] = f"error: {e}"


        try:
            t0 = time.time()
            r = requests.get(
                "https://api.openweathermap.org/data/2.5/weather",
                params={"q": "London", "appid": settings.OPENWEATHER_API_KEY},
                timeout=2,
            )
            latency = round(time.time() - t0, 3)
            result["external_api_latency_s"] = latency
            if r.status_code == 200:
                result["external_api"] = "ok"
            else:
                result["external_api"] = f"status={r.status_code}"
        except Exception as e:
            result["external_api"] = f"error: {e}"

        code = status.HTTP_200_OK if result["database"] == "ok" and result["external_api"] == "ok" else status.HTTP_503_SERVICE_UNAVAILABLE
        return Response(result, status=code)

