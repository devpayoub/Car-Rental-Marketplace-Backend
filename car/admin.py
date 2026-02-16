from django.contrib import admin
from .models import Car, CarImage


class CarImageInline(admin.TabularInline):
    model = CarImage
    extra = 1
    fields = ['image', 'is_primary']


@admin.register(Car)
class CarAdmin(admin.ModelAdmin):
    list_display = ['title', 'brand', 'model', 'agency', 'category', 'price_per_day', 'available', 'created_at']
    list_filter = ['category', 'transmission', 'fuel_type', 'available', 'location_country']
    search_fields = ['title', 'brand', 'model', 'license_plate', 'agency__name']
    readonly_fields = ['created_at', 'updated_at']
    inlines = [CarImageInline]
    
    fieldsets = (
        ('Basic Information', {
            'fields': ('agency', 'title', 'brand', 'model', 'year', 'license_plate')
        }),
        ('Specifications', {
            'fields': ('category', 'transmission', 'fuel_type', 'engine_power', 'mileage', 'seats', 'doors', 'color')
        }),
        ('Description', {
            'fields': ('description', 'features')
        }),
        ('Pricing', {
            'fields': ('price_per_day', 'price_per_week', 'price_per_month', 'security_deposit')
        }),
        ('Location & Availability', {
            'fields': ('location_city', 'location_country', 'available', 'availability_start_date', 'availability_end_date')
        }),
        ('Timestamps', {
            'fields': ('created_at', 'updated_at')
        }),
    )


@admin.register(CarImage)
class CarImageAdmin(admin.ModelAdmin):
    list_display = ['car', 'is_primary', 'created_at']
    list_filter = ['is_primary', 'created_at']
    search_fields = ['car__title']
