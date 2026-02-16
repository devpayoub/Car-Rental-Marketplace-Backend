from rest_framework import status
from rest_framework.views import APIView
from rest_framework.response import Response
from rest_framework.permissions import IsAuthenticated
from drf_spectacular.utils import extend_schema
from agency.models import Agency
from account.permissions import IsAdmin


class ApproveAgencyView(APIView):
    """
    POST /api/admin/agencies/{id}/approve/
    Approve an agency (Admin only)
    """
    permission_classes = [IsAuthenticated, IsAdmin]
    
    @extend_schema(
        description="Approve an agency",
        responses={200: {"type": "object", "properties": {"message": {"type": "string"}}}}
    )
    def post(self, request, id):
        try:
            agency = Agency.objects.get(id=id)
        except Agency.DoesNotExist:
            return Response(
                {"error": "Agency not found"},
                status=status.HTTP_404_NOT_FOUND
            )
        
        if agency.status == 'APPROVED':
            return Response(
                {"message": "Agency is already approved"},
                status=status.HTTP_200_OK
            )
        
        agency.status = 'APPROVED'
        agency.save()
        
        return Response(
            {"message": f"Agency '{agency.name}' has been approved successfully"},
            status=status.HTTP_200_OK
        )


class RejectAgencyView(APIView):
    """
    POST /api/admin/agencies/{id}/reject/
    Reject an agency (Admin only)
    """
    permission_classes = [IsAuthenticated, IsAdmin]
    
    @extend_schema(
        description="Reject an agency",
        responses={200: {"type": "object", "properties": {"message": {"type": "string"}}}}
    )
    def post(self, request, id):
        try:
            agency = Agency.objects.get(id=id)
        except Agency.DoesNotExist:
            return Response(
                {"error": "Agency not found"},
                status=status.HTTP_404_NOT_FOUND
            )
        
        if agency.status == 'REJECTED':
            return Response(
                {"message": "Agency is already rejected"},
                status=status.HTTP_200_OK
            )
        
        agency.status = 'REJECTED'
        agency.save()
        
        return Response(
            {"message": f"Agency '{agency.name}' has been rejected"},
            status=status.HTTP_200_OK
        )
