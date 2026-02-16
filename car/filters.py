import django_filters
from .models import Car


class CarFilter(django_filters.FilterSet):
    """Filter class for Car model"""
    min_price = django_filters.NumberFilter(field_name='price_per_day', lookup_expr='gte')
    max_price = django_filters.NumberFilter(field_name='price_per_day', lookup_expr='lte')
    city = django_filters.CharFilter(field_name='location_city', lookup_expr='icontains')
    
    available_from = django_filters.DateFilter(field_name='availability_start_date', lookup_expr='lte')
    available_to = django_filters.DateFilter(field_name='availability_end_date', lookup_expr='gte')
    
    class Meta:
        model = Car
        fields = {
            'agency': ['exact'],
            'category': ['exact'],
            'transmission': ['exact'],
            'fuel_type': ['exact'],
            'available': ['exact'],
            'brand': ['icontains'],
            'model': ['icontains'],
        }
