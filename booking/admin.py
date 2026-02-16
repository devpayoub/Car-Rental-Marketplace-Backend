from django.contrib import admin
from .models import Booking


@admin.register(Booking)
class BookingAdmin(admin.ModelAdmin):
    list_display = ['id', 'car', 'customer', 'start_date', 'end_date', 'total_price', 'status', 'created_at']
    list_filter = ['status', 'created_at', 'start_date']
    search_fields = ['car__title', 'customer__email', 'customer__name']
    readonly_fields = ['total_price', 'created_at', 'updated_at']
    
    fieldsets = (
        ('Booking Details', {
            'fields': ('car', 'customer', 'start_date', 'end_date')
        }),
        ('Pricing', {
            'fields': ('total_price',)
        }),
        ('Status', {
            'fields': ('status',)
        }),
        ('Timestamps', {
            'fields': ('created_at', 'updated_at')
        }),
    )
