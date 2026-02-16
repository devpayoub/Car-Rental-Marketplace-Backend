from rest_framework import viewsets, status, permissions
from rest_framework.decorators import action
from rest_framework.response import Response
from django.db.models import Count, Sum, Q
from django.utils import timezone
from datetime import timedelta
from drf_spectacular.utils import extend_schema, OpenApiExample, OpenApiParameter
from .models import Agency
from .serializers import AgencySerializer, AgencyListSerializer, AgencyCreateSerializer
from account.permissions import IsAgency, IsAdmin, IsAgencyOwner


class AgencyViewSet(viewsets.ModelViewSet):
    """
    ViewSet for Agency CRUD operations.
    
    - POST /api/agencies/ - Create agency (AGENCY role only)
    - GET /api/agencies/ - List all approved agencies (Public)
    - GET /api/agencies/{id}/ - Get agency details (Public)
    - PUT /api/agencies/{id}/ - Update agency (Owner only)
    - DELETE /api/agencies/{id}/ - Delete agency (Owner or Admin)
    """
    queryset = Agency.objects.all()
    
    def get_serializer_class(self):
        if self.action == 'list':
            return AgencyListSerializer
        elif self.action in ['create', 'update', 'partial_update']:
            return AgencyCreateSerializer
        return AgencySerializer
    
    def get_permissions(self):
        if self.action == 'create':
            return [permissions.IsAuthenticated(), IsAgency()]
        elif self.action in ['update', 'partial_update', 'destroy']:
            return [permissions.IsAuthenticated(), IsAgencyOwner()]
        return [permissions.AllowAny()]
    
    @action(detail=False, methods=['get'], permission_classes=[permissions.IsAuthenticated])
    def me(self, request):
        """
        GET /api/agencies/me/
        Returns the agency profile for the authenticated user
        """
        try:
            agency = Agency.objects.get(user=request.user)
            serializer = AgencySerializer(agency, context={'request': request})
            return Response(serializer.data)
        except Agency.DoesNotExist:
            return Response(
                {"error": "You do not have an agency profile."},
                status=status.HTTP_404_NOT_FOUND
            )

    def get_queryset(self):
        queryset = Agency.objects.all()
        
        # Optional status filtering for admins
        status_param = self.request.query_params.get('status')
        if status_param and self.request.user.is_authenticated and self.request.user.role == 'ADMIN':
            queryset = queryset.filter(status=status_param)
        elif not self.request.user.is_authenticated or self.request.user.role == 'CUSTOMER':
            # Non-authenticated users and customers only see approved agencies
            queryset = queryset.filter(status='APPROVED')
        
        # Agencies see only their own agency in list view
        if self.request.user.is_authenticated and self.request.user.role == 'AGENCY':
            if self.action == 'list':
                queryset = queryset.filter(user=self.request.user)
        
        return queryset
    
    @extend_schema(
        request=AgencyCreateSerializer,
        responses={201: AgencySerializer},
        examples=[
            OpenApiExample(
                'Create Agency',
                value={
                    "name": "Premium Car Rentals",
                    "description": "Luxury and economy car rentals in Tunisia",
                    "location_city": "Tunis",
                    "location_country": "Tunisia",
                    "phone": "+216 12 345 678",
                    "email": "contact@premiumcars.tn"
                },
                request_only=True,
            )
        ]
    )
    def create(self, request, *args, **kwargs):
        # Check if user already has an agency
        if Agency.objects.filter(user=request.user).exists():
            return Response(
                {"error": "You already have an agency profile. Use PUT to update it."},
                status=status.HTTP_400_BAD_REQUEST
            )
        
        serializer = self.get_serializer(data=request.data)
        serializer.is_valid(raise_exception=True)
        serializer.save(user=request.user)
        
        # Return full details
        response_serializer = AgencySerializer(serializer.instance)
        return Response(response_serializer.data, status=status.HTTP_201_CREATED)
    
    @extend_schema(
        request=AgencyCreateSerializer,
        responses={200: AgencySerializer}
    )
    def update(self, request, *args, **kwargs):
        partial = kwargs.pop('partial', False)
        instance = self.get_object()
        serializer = self.get_serializer(instance, data=request.data, partial=partial)
        serializer.is_valid(raise_exception=True)
        serializer.save()
        
        # Return full details
        response_serializer = AgencySerializer(serializer.instance)
        return Response(response_serializer.data)
    
    @extend_schema(
        description="Get agency dashboard statistics",
        responses={200: {
            "type": "object",
            "properties": {
                "total_cars": {"type": "integer"},
                "total_bookings": {"type": "integer"},
                "active_bookings": {"type": "integer"},
                "monthly_revenue": {"type": "number"}
            }
        }}
    )
    @action(detail=False, methods=['get'], permission_classes=[permissions.IsAuthenticated, IsAgency])
    def dashboard(self, request):
        """
        GET /api/agencies/dashboard/
        Returns dashboard statistics for the authenticated agency
        """
        try:
            agency = Agency.objects.get(user=request.user)
        except Agency.DoesNotExist:
            return Response(
                {"error": "Agency profile not found"},
                status=status.HTTP_404_NOT_FOUND
            )
        
        # Calculate statistics
        from car.models import Car
        from booking.models import Booking
        
        total_cars = Car.objects.filter(agency=agency).count()
        
        # Get all bookings for this agency's cars
        all_bookings = Booking.objects.filter(car__agency=agency)
        total_bookings = all_bookings.count()
        
        # Active bookings (confirmed and current)
        today = timezone.now().date()
        active_bookings = all_bookings.filter(
            status='CONFIRMED',
            start_date__lte=today,
            end_date__gte=today
        ).count()
        
        # Monthly revenue (last 30 days, completed bookings)
        thirty_days_ago = today - timedelta(days=30)
        monthly_revenue = all_bookings.filter(
            status='COMPLETED',
            created_at__gte=thirty_days_ago
        ).aggregate(total=Sum('total_price'))['total'] or 0
        
        return Response({
            "total_cars": total_cars,
            "total_bookings": total_bookings,
            "active_bookings": active_bookings,
            "monthly_revenue": float(monthly_revenue)
        })
