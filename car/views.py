from rest_framework import viewsets, permissions, status
from rest_framework.response import Response
from django_filters.rest_framework import DjangoFilterBackend
from rest_framework.filters import SearchFilter, OrderingFilter
from drf_spectacular.utils import extend_schema, OpenApiExample, OpenApiParameter
from .models import Car, CarImage
from .serializers import CarSerializer, CarListSerializer, CarCreateSerializer
from .filters import CarFilter
from agency.models import Agency
from account.permissions import IsAgency, IsAgencyOwner


class CarViewSet(viewsets.ModelViewSet):
    """
    ViewSet for Car CRUD operations.
    
    - POST /api/cars/ - Create car (AGENCY only)
    - GET /api/cars/ - List cars with filters (Public)
    - GET /api/cars/{id}/ - Get car details (Public)
    - PUT /api/cars/{id}/ - Update car (Owner agency only)
    - DELETE /api/cars/{id}/ - Delete car (Owner agency only)
    """
    queryset = Car.objects.select_related('agency').prefetch_related('images').all()
    filter_backends = [DjangoFilterBackend, SearchFilter, OrderingFilter]
    filterset_class = CarFilter
    search_fields = ['title', 'brand', 'model', 'description']
    ordering_fields = ['price_per_day', 'created_at', 'year']
    ordering = ['-created_at']
    
    def get_serializer_class(self):
        if self.action == 'list':
            return CarListSerializer
        elif self.action in ['create', 'update', 'partial_update']:
            return CarCreateSerializer
        return CarSerializer
    
    def get_permissions(self):
        if self.action == 'create':
            return [permissions.IsAuthenticated(), IsAgency()]
        elif self.action in ['update', 'partial_update', 'destroy']:
            return [permissions.IsAuthenticated(), IsAgencyOwner()]
        return [permissions.AllowAny()]
    
    @extend_schema(
        request=CarCreateSerializer,
        responses={201: CarSerializer},
        examples=[
            OpenApiExample(
                'Create Car',
                value={
                    "title": "Toyota Corolla 2023 Automatic",
                    "brand": "Toyota",
                    "model": "Corolla",
                    "year": 2023,
                    "category": "SEDAN",
                    "transmission": "AUTOMATIC",
                    "fuel_type": "PETROL",
                    "engine_power": "132hp",
                    "mileage": 12000,
                    "seats": 5,
                    "doors": 4,
                    "color": "White",
                    "license_plate": "TUN-1234",
                    "description": "Clean and comfortable sedan",
                    "price_per_day": 70,
                    "price_per_week": 450,
                    "price_per_month": 1500,
                    "security_deposit": 300,
                    "location_city": "Tunis",
                    "location_country": "Tunisia",
                    "available": True,
                    "features": {
                        "air_conditioning": True,
                        "gps": True,
                        "bluetooth": True
                    }
                },
                request_only=True,
            )
        ]
    )
    def create(self, request, *args, **kwargs):
        # Get the agency for the authenticated user
        try:
            agency = Agency.objects.get(user=request.user)
        except Agency.DoesNotExist:
            return Response(
                {"error": "You must create an agency profile before adding cars."},
                status=status.HTTP_400_BAD_REQUEST
            )
        
        # Check if agency is approved
        if agency.status != 'APPROVED':
            return Response(
                {"error": "Your agency must be approved before you can add cars."},
                status=status.HTTP_403_FORBIDDEN
            )
        
        serializer = self.get_serializer(data=request.data)
        serializer.is_valid(raise_exception=True)
        
        # Save car with agency (images are handled in serializer.create)
        car = serializer.save(agency=agency)
        
        # Return full details
        response_serializer = CarSerializer(car, context={'request': request})
        return Response(response_serializer.data, status=status.HTTP_201_CREATED)
    
    @extend_schema(
        parameters=[
            OpenApiParameter(name='agency', description='Filter by agency ID', required=False, type=int),
            OpenApiParameter(name='min_price', description='Minimum price per day', required=False, type=float),
            OpenApiParameter(name='max_price', description='Maximum price per day', required=False, type=float),
            OpenApiParameter(name='category', description='Car category (SUV, SEDAN, etc.)', required=False, type=str),
            OpenApiParameter(name='city', description='Location city', required=False, type=str),
            OpenApiParameter(name='available', description='Availability status', required=False, type=bool),
        ]
    )
    def list(self, request, *args, **kwargs):
        return super().list(request, *args, **kwargs)
    
    @extend_schema(
        request=CarCreateSerializer,
        responses={200: CarSerializer}
    )
    def update(self, request, *args, **kwargs):
        partial = kwargs.pop('partial', False)
        instance = self.get_object()
        serializer = self.get_serializer(instance, data=request.data, partial=partial)
        serializer.is_valid(raise_exception=True)
        
        # Save car (images are handled in serializer.update)
        car = serializer.save()
        
        # Return full details
        response_serializer = CarSerializer(car, context={'request': request})
        return Response(response_serializer.data)
