from django.contrib import admin
from .models import Agency


@admin.register(Agency)
class AgencyAdmin(admin.ModelAdmin):
    list_display = ['name', 'user', 'location_city', 'location_country', 'status', 'created_at']
    list_filter = ['status', 'location_country', 'created_at']
    search_fields = ['name', 'email', 'phone', 'user__email']
    readonly_fields = ['created_at', 'updated_at']
    
    fieldsets = (
        ('Basic Information', {
            'fields': ('user', 'name', 'logo', 'description')
        }),
        ('Contact Information', {
            'fields': ('email', 'phone', 'location_city', 'location_country')
        }),
        ('Status', {
            'fields': ('status',)
        }),
        ('Timestamps', {
            'fields': ('created_at', 'updated_at')
        }),
    )
