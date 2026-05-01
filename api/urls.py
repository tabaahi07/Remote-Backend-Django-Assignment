from django.urls import path
from .views import FuelRouteView # Make sure this name matches your views.py

urlpatterns = [
    path('route/', FuelRouteView.as_view(), name='fuel-route'),
]