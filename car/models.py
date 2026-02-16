from django.db import models
from agency.models import Agency


class Car(models.Model):
    CATEGORY_CHOICES = (
        ('SUV', 'SUV'),
        ('SEDAN', 'Sedan'),
        ('HATCHBACK', 'Hatchback'),
        ('LUXURY', 'Luxury'),
        ('VAN', 'Van'),
        ('PICKUP', 'Pickup'),
    )
    
    TRANSMISSION_CHOICES = (
        ('MANUAL', 'Manual'),
        ('AUTOMATIC', 'Automatic'),
    )
    
    FUEL_CHOICES = (
        ('PETROL', 'Petrol'),
        ('DIESEL', 'Diesel'),
        ('HYBRID', 'Hybrid'),
        ('ELECTRIC', 'Electric'),
    )
    
    agency = models.ForeignKey(Agency, on_delete=models.CASCADE, related_name='cars')
    title = models.CharField(max_length=255)
    brand = models.CharField(max_length=100)
    model = models.CharField(max_length=100)
    year = models.IntegerField()
    category = models.CharField(max_length=20, choices=CATEGORY_CHOICES)
    transmission = models.CharField(max_length=10, choices=TRANSMISSION_CHOICES)
    fuel_type = models.CharField(max_length=10, choices=FUEL_CHOICES)
    engine_power = models.CharField(max_length=50)
    mileage = models.IntegerField(help_text="Mileage in kilometers")
    seats = models.IntegerField()
    doors = models.IntegerField()
    color = models.CharField(max_length=50)
    license_plate = models.CharField(max_length=50, unique=True)
    description = models.TextField()
    price_per_day = models.DecimalField(max_digits=10, decimal_places=2)
    price_per_week = models.DecimalField(max_digits=10, decimal_places=2)
    price_per_month = models.DecimalField(max_digits=10, decimal_places=2)
    security_deposit = models.DecimalField(max_digits=10, decimal_places=2)
    location_city = models.CharField(max_length=100)
    location_country = models.CharField(max_length=100)
    available = models.BooleanField(default=True)
    availability_start_date = models.DateField(blank=True, null=True)
    availability_end_date = models.DateField(blank=True, null=True)
    features = models.JSONField(default=dict, help_text="JSON object with features like AC, GPS, Bluetooth, etc.")
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)
    
    class Meta:
        ordering = ['-created_at']
        indexes = [
            models.Index(fields=['category']),
            models.Index(fields=['location_city']),
            models.Index(fields=['available']),
        ]
    
    def __str__(self):
        return f"{self.title} - {self.license_plate}"


class CarImage(models.Model):
    car = models.ForeignKey(Car, on_delete=models.CASCADE, related_name='images')
    image = models.ImageField(upload_to='car_images/')
    is_primary = models.BooleanField(default=False)
    created_at = models.DateTimeField(auto_now_add=True)
    
    class Meta:
        ordering = ['-is_primary', 'created_at']
    
    def __str__(self):
        return f"Image for {self.car.title}"
