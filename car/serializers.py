from rest_framework import serializers
from .models import Car, CarImage
from agency.serializers import AgencyListSerializer


class CarImageSerializer(serializers.ModelSerializer):
    class Meta:
        model = CarImage
        fields = ['id', 'image', 'is_primary', 'created_at']
        read_only_fields = ['id', 'created_at']


class CarSerializer(serializers.ModelSerializer):
    """Full car details with images and agency info"""
    images = CarImageSerializer(many=True, read_only=True)
    agency_details = AgencyListSerializer(source='agency', read_only=True)
    images_upload = serializers.ListField(
        child=serializers.ImageField(),
        write_only=True,
        required=False,
        help_text="Upload one or more car images."
    )
    
    class Meta:
        model = Car
        fields = [
            'id', 'agency', 'agency_details', 'title', 'brand', 'model', 'year',
            'category', 'transmission', 'fuel_type', 'engine_power', 'mileage',
            'seats', 'doors', 'color', 'license_plate', 'description',
            'price_per_day', 'price_per_week', 'price_per_month', 'security_deposit',
            'location_city', 'location_country', 'available',
            'availability_start_date', 'availability_end_date', 'features',
            'images', 'images_upload', 'created_at', 'updated_at'
        ]
        read_only_fields = ['id', 'agency', 'created_at', 'updated_at']
    
    def create(self, validated_data):
        images_upload = validated_data.pop('images_upload', [])
        car = Car.objects.create(**validated_data)
        
        # Create images
        for idx, image in enumerate(images_upload):
            CarImage.objects.create(
                car=car,
                image=image,
                is_primary=(idx == 0)  # First image is primary
            )
        
        return car
    
    def update(self, instance, validated_data):
        images_upload = validated_data.pop('images_upload', [])
        
        # Update car fields
        for attr, value in validated_data.items():
            setattr(instance, attr, value)
        instance.save()
        
        # Add new images if provided
        if images_upload:
            has_primary = instance.images.filter(is_primary=True).exists()
            for idx, image in enumerate(images_upload):
                CarImage.objects.create(
                    car=instance, 
                    image=image,
                    is_primary=(not has_primary and idx == 0)
                )
        
        return instance


class CarListSerializer(serializers.ModelSerializer):
    """Minimal serializer for listing cars"""
    primary_image = serializers.SerializerMethodField()
    agency_name = serializers.CharField(source='agency.name', read_only=True)
    
    class Meta:
        model = Car
        fields = [
            'id', 'title', 'brand', 'model', 'year', 'category',
            'price_per_day', 'location_city', 'available',
            'primary_image', 'agency_name'
        ]
    
    def get_primary_image(self, obj):
        primary = obj.images.filter(is_primary=True).first()
        if primary:
            request = self.context.get('request')
            if request:
                return request.build_absolute_uri(primary.image.url)
        return None


class CarCreateSerializer(serializers.ModelSerializer):
    """Serializer for creating cars"""
    images_upload = serializers.ListField(
        child=serializers.ImageField(),
        write_only=True,
        required=False,
        help_text="Upload one or more car images. First image will be set as primary."
    )
    
    class Meta:
        model = Car
        fields = [
            'title', 'brand', 'model', 'year', 'category', 'transmission',
            'fuel_type', 'engine_power', 'mileage', 'seats', 'doors', 'color',
            'license_plate', 'description', 'price_per_day', 'price_per_week',
            'price_per_month', 'security_deposit', 'location_city', 'location_country',
            'available', 'availability_start_date', 'availability_end_date',
            'features', 'images_upload'
        ]
    
    def create(self, validated_data):
        images_upload = validated_data.pop('images_upload', [])
        car = Car.objects.create(**validated_data)
        
        # Create images
        for idx, image in enumerate(images_upload):
            CarImage.objects.create(
                car=car,
                image=image,
                is_primary=(idx == 0)  # First image is primary
            )
        
        return car
    
    def update(self, instance, validated_data):
        images_upload = validated_data.pop('images_upload', [])
        
        # Update car fields
        for attr, value in validated_data.items():
            setattr(instance, attr, value)
        instance.save()
        
        # Add new images if provided
        if images_upload:
            has_primary = instance.images.filter(is_primary=True).exists()
            for idx, image in enumerate(images_upload):
                CarImage.objects.create(
                    car=instance, 
                    image=image,
                    is_primary=(not has_primary and idx == 0)
                )
        
        return instance
    
    def validate_license_plate(self, value):
        # Check if license plate is unique
        car_id = self.instance.id if self.instance else None
        if Car.objects.filter(license_plate=value).exclude(id=car_id).exists():
            raise serializers.ValidationError("A car with this license plate already exists.")
        return value
