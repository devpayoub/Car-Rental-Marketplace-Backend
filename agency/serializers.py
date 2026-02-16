from rest_framework import serializers
from .models import Agency
from account.models import User


class AgencySerializer(serializers.ModelSerializer):
    """Full agency details serializer"""
    user_email = serializers.EmailField(source='user.email', read_only=True)
    user_name = serializers.CharField(source='user.name', read_only=True)
    
    class Meta:
        model = Agency
        fields = [
            'id', 'user', 'user_email', 'user_name', 'name', 'logo', 
            'description', 'location_city', 'location_country', 
            'phone', 'email', 'status', 'created_at', 'updated_at'
        ]
        read_only_fields = ['id', 'user', 'status', 'created_at', 'updated_at']


class AgencyListSerializer(serializers.ModelSerializer):
    """Minimal serializer for listing agencies"""
    class Meta:
        model = Agency
        fields = ['id', 'name', 'logo', 'location_city', 'location_country', 'status']


class AgencyCreateSerializer(serializers.ModelSerializer):
    """Serializer for creating/updating agencies"""
    class Meta:
        model = Agency
        fields = [
            'name', 'logo', 'description', 'location_city', 
            'location_country', 'phone', 'email'
        ]
    
    def validate(self, attrs):
        # Ensure the user creating the agency has AGENCY role
        request = self.context.get('request')
        if request and request.user.role != 'AGENCY':
            raise serializers.ValidationError("Only users with AGENCY role can create an agency profile.")
        return attrs
