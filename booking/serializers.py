from rest_framework import serializers
from .models import Booking
from car.serializers import CarListSerializer
from django.utils import timezone


class BookingSerializer(serializers.ModelSerializer):
    """Full booking details"""
    car_details = CarListSerializer(source='car', read_only=True)
    customer_name = serializers.CharField(source='customer.name', read_only=True)
    customer_email = serializers.EmailField(source='customer.email', read_only=True)
    
    class Meta:
        model = Booking
        fields = [
            'id', 'car', 'car_details', 'customer', 'customer_name', 'customer_email',
            'customer_phone', 'start_date', 'end_date', 'total_price', 'status',
            'payment_status', 'cancellation_reason', 'cancellation_notes', 'notes',
            'confirmed_at', 'completed_at', 'pickup_location', 'dropoff_location',
            'created_at', 'updated_at'
        ]
        read_only_fields = [
            'id', 'customer', 'total_price', 'payment_status', 
            'confirmed_at', 'completed_at', 'created_at', 'updated_at'
        ]


class BookingCreateSerializer(serializers.ModelSerializer):
    """Serializer for creating bookings"""
    class Meta:
        model = Booking
        fields = [
            'car', 'start_date', 'end_date', 'customer_name', 
            'customer_email', 'customer_phone', 'notes',
            'pickup_location', 'dropoff_location'
        ]
    
    def validate(self, attrs):
        car = attrs.get('car')
        start_date = attrs.get('start_date')
        end_date = attrs.get('end_date')
        
        # Validate dates
        if start_date and end_date:
            if end_date < start_date:
                raise serializers.ValidationError("End date must be after start date.")
            
            if start_date < timezone.now().date():
                raise serializers.ValidationError("Start date cannot be in the past.")
        
        # Check if car is available
        if not car.available:
            raise serializers.ValidationError("This car is not available for booking.")
        
        # Check for conflicting bookings
        conflicting_bookings = Booking.objects.filter(
            car=car,
            status__in=['PENDING', 'CONFIRMED']
        ).filter(
            start_date__lte=end_date,
            end_date__gte=start_date
        )
        
        # Exclude current booking if updating
        if self.instance:
            conflicting_bookings = conflicting_bookings.exclude(id=self.instance.id)
        
        if conflicting_bookings.exists():
            raise serializers.ValidationError(
                "This car is already booked for the selected dates. "
                "Please choose different dates."
            )
        
        return attrs
    
    def create(self, validated_data):
        # Calculate total price
        booking = Booking(**validated_data)
        booking.total_price = booking.calculate_total_price()
        booking.save()
        return booking
    
    def update(self, instance, validated_data):
        instance.start_date = validated_data.get('start_date', instance.start_date)
        instance.end_date = validated_data.get('end_date', instance.end_date)
        instance.car = validated_data.get('car', instance.car)
        
        # Recalculate total price
        instance.total_price = instance.calculate_total_price()
        instance.save()
        return instance


class BookingListSerializer(serializers.ModelSerializer):
    """Minimal serializer for listing bookings"""
    car_title = serializers.CharField(source='car.title', read_only=True)
    car_brand = serializers.CharField(source='car.brand', read_only=True)
    
    class Meta:
        model = Booking
        fields = [
            'id', 'car_title', 'car_brand', 'start_date', 'end_date',
            'total_price', 'status', 'created_at'
        ]
