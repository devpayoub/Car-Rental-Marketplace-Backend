from rest_framework import viewsets, permissions, status
from rest_framework.response import Response
from rest_framework.decorators import action
from drf_spectacular.utils import extend_schema, OpenApiExample
from .models import Booking
from .serializers import BookingSerializer, BookingCreateSerializer, BookingListSerializer
from account.permissions import IsCustomer


class IsBookingOwnerOrAgency(permissions.BasePermission):
    """
    Permission to allow booking owner or car's agency to view/modify booking
    """
    def has_object_permission(self, request, view, obj):
        # Customer can only see their own bookings
        if request.user.role == 'CUSTOMER':
            return obj.customer == request.user
        
        # Agency can see bookings for their cars
        if request.user.role == 'AGENCY':
            return obj.car.agency.user == request.user
        
        # Admin can see all
        if request.user.role == 'ADMIN':
            return True
        
        return False


class BookingViewSet(viewsets.ModelViewSet):
    """
    ViewSet for Booking CRUD operations.
    
    - POST /api/bookings/ - Create booking (CUSTOMER only)
    - GET /api/bookings/ - List user's bookings
    - GET /api/bookings/{id}/ - Get booking details
    - PUT /api/bookings/{id}/ - Update booking
    - DELETE /api/bookings/{id}/ - Cancel booking
    """
    queryset = Booking.objects.select_related('car', 'customer').all()
    permission_classes = [permissions.IsAuthenticated, IsBookingOwnerOrAgency]
    
    def get_serializer_class(self):
        if self.action == 'list':
            return BookingListSerializer
        elif self.action in ['create', 'update', 'partial_update']:
            return BookingCreateSerializer
        return BookingSerializer
    
    def get_queryset(self):
        user = self.request.user
        
        # Customers see only their bookings
        if user.role == 'CUSTOMER':
            return Booking.objects.filter(customer=user)
        
        # Agencies see bookings for their cars
        elif user.role == 'AGENCY':
            return Booking.objects.filter(car__agency__user=user)
        
        # Admins see all bookings
        elif user.role == 'ADMIN':
            return Booking.objects.all()
        
        return Booking.objects.none()
    
    @extend_schema(
        request=BookingCreateSerializer,
        responses={201: BookingSerializer},
        examples=[
            OpenApiExample(
                'Create Booking',
                value={
                    "car": 1,
                    "start_date": "2026-03-01",
                    "end_date": "2026-03-05"
                },
                request_only=True,
            )
        ]
    )
    def create(self, request, *args, **kwargs):
        # Only customers can create bookings
        if request.user.role != 'CUSTOMER':
            return Response(
                {"error": "Only customers can create bookings."},
                status=status.HTTP_403_FORBIDDEN
            )
        
        serializer = self.get_serializer(data=request.data)
        serializer.is_valid(raise_exception=True)
        booking = serializer.save(customer=request.user)
        
        # Return full details
        response_serializer = BookingSerializer(booking, context={'request': request})
        return Response(response_serializer.data, status=status.HTTP_201_CREATED)
    
    @extend_schema(
        request=BookingCreateSerializer,
        responses={200: BookingSerializer}
    )
    def update(self, request, *args, **kwargs):
        instance = self.get_object()
        
        # Only allow updates if booking is PENDING
        if instance.status not in ['PENDING']:
            return Response(
                {"error": "Only pending bookings can be modified."},
                status=status.HTTP_400_BAD_REQUEST
            )
        
        partial = kwargs.pop('partial', False)
        serializer = self.get_serializer(instance, data=request.data, partial=partial)
        serializer.is_valid(raise_exception=True)
        booking = serializer.save()
        
        # Return full details
        response_serializer = BookingSerializer(booking, context={'request': request})
        return Response(response_serializer.data)
    
    def destroy(self, request, *args, **kwargs):
        instance = self.get_object()
        
        # Mark as cancelled instead of deleting
        instance.status = 'CANCELLED'
        instance.save()
        
        return Response(
            {"message": "Booking cancelled successfully."},
            status=status.HTTP_200_OK
        )
    
    @action(detail=True, methods=['post'], permission_classes=[permissions.IsAuthenticated])
    def cancel(self, request, pk=None):
        """
        POST /api/bookings/{id}/cancel/
        Cancel a booking with a reason and notes.
        """
        booking = self.get_object()
        reason = request.data.get('reason')
        notes = request.data.get('notes')

        if not reason:
            return Response(
                {"error": "Cancellation reason is required."},
                status=status.HTTP_400_BAD_REQUEST
            )

        booking.status = 'CANCELLED'
        booking.cancellation_reason = reason
        booking.cancellation_notes = notes
        booking.save()

        serializer = BookingSerializer(booking, context={'request': request})
        return Response(serializer.data)

    def destroy(self, request, *args, **kwargs):
        instance = self.get_object()
        
        # Mark as cancelled instead of deleting
        instance.status = 'CANCELLED'
        instance.save()
        
        return Response(
            {"message": "Booking cancelled successfully."},
            status=status.HTTP_200_OK
        )
    
    @action(detail=True, methods=['post'], permission_classes=[permissions.IsAuthenticated])
    def confirm(self, request, pk=None):
        """
        POST /api/bookings/{id}/confirm/
        Confirm a booking (Agency only)
        """
        booking = self.get_object()
        
        # Only agency can confirm
        if request.user.role != 'AGENCY' or booking.car.agency.user != request.user:
            return Response(
                {"error": "Only the car's agency can confirm bookings."},
                status=status.HTTP_403_FORBIDDEN
            )
        
        if booking.status != 'PENDING':
            return Response(
                {"error": "Only pending bookings can be confirmed."},
                status=status.HTTP_400_BAD_REQUEST
            )
        
        booking.status = 'CONFIRMED'
        booking.confirmed_at = timezone.now()
        booking.save()
        
        serializer = BookingSerializer(booking, context={'request': request})
        return Response(serializer.data)
    
    @action(detail=True, methods=['post'], permission_classes=[permissions.IsAuthenticated])
    def complete(self, request, pk=None):
        """
        POST /api/bookings/{id}/complete/
        Mark booking as completed (Agency only)
        """
        booking = self.get_object()
        
        # Only agency can complete
        if request.user.role != 'AGENCY' or booking.car.agency.user != request.user:
            return Response(
                {"error": "Only the car's agency can complete bookings."},
                status=status.HTTP_403_FORBIDDEN
            )
        
        if booking.status != 'CONFIRMED':
            return Response(
                {"error": "Only confirmed bookings can be completed."},
                status=status.HTTP_400_BAD_REQUEST
            )
        
        booking.status = 'COMPLETED'
        booking.completed_at = timezone.now()
        booking.save()
        
        serializer = BookingSerializer(booking, context={'request': request})
        return Response(serializer.data)
