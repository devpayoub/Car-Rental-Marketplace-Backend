from django.db import models
from django.conf import settings
from car.models import Car


class Booking(models.Model):
    STATUS_CHOICES = (
        ('PENDING', 'Pending'),
        ('CONFIRMED', 'Confirmed'),
        ('CANCELLED', 'Cancelled'),
        ('COMPLETED', 'Completed'),
    )
    
    PAYMENT_STATUS_CHOICES = (
        ('UNPAID', 'Unpaid'),
        ('PENDING', 'Pending'),
        ('PAID', 'Paid'),
        ('REFUNDED', 'Refunded'),
    )
    
    car = models.ForeignKey(Car, on_delete=models.CASCADE, related_name='bookings')
    customer = models.ForeignKey(settings.AUTH_USER_MODEL, on_delete=models.CASCADE, related_name='bookings')
    customer_name = models.CharField(max_length=255, blank=True, null=True)
    customer_email = models.EmailField(blank=True, null=True)
    customer_phone = models.CharField(max_length=20, blank=True, null=True)
    start_date = models.DateField()
    end_date = models.DateField()
    total_price = models.DecimalField(max_digits=10, decimal_places=2)
    status = models.CharField(max_length=10, choices=STATUS_CHOICES, default='PENDING')
    payment_status = models.CharField(max_length=10, choices=PAYMENT_STATUS_CHOICES, default='UNPAID')
    cancellation_reason = models.CharField(max_length=255, blank=True, null=True)
    cancellation_notes = models.TextField(blank=True, null=True)
    notes = models.TextField(blank=True, null=True)
    confirmed_at = models.DateTimeField(blank=True, null=True)
    completed_at = models.DateTimeField(blank=True, null=True)
    pickup_location = models.CharField(max_length=255, blank=True, null=True)
    dropoff_location = models.CharField(max_length=255, blank=True, null=True)
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)
    
    class Meta:
        ordering = ['-created_at']
        indexes = [
            models.Index(fields=['status']),
            models.Index(fields=['start_date', 'end_date']),
        ]
    
    def __str__(self):
        return f"Booking #{self.id} - {self.car.title} by {self.customer.email}"
    
    def calculate_total_price(self):
        """Calculate total price based on rental duration"""
        from datetime import timedelta
        
        if not self.start_date or not self.end_date:
            return 0
        
        duration = (self.end_date - self.start_date).days + 1  # Include both start and end date
        
        # Use monthly rate if >= 30 days
        if duration >= 30:
            months = duration / 30
            return self.car.price_per_month * months
        # Use weekly rate if >= 7 days
        elif duration >= 7:
            weeks = duration / 7
            return self.car.price_per_week * weeks
        # Use daily rate
        else:
            return self.car.price_per_day * duration
