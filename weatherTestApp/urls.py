from django.urls import path
from .views import IndexView, FetchWeatherView, QueryHistoryView, ExportCSVView, HealthCheckView


urlpatterns = [
    path('', IndexView.as_view(), name='index'),
    path('api/fetch/', FetchWeatherView.as_view(), name='fetch'),
    path('api/history/', QueryHistoryView.as_view(), name='history'),
    path('api/export/', ExportCSVView.as_view(), name='export'),
    path('health/', HealthCheckView.as_view(), name='health'),
]