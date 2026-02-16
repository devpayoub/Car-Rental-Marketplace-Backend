from rest_framework import viewsets, permissions, status
from rest_framework.response import Response
from .models import ContactSubmission
from .serializers import ContactSubmissionSerializer

class ContactSubmissionViewSet(viewsets.ModelViewSet):
    """
    ViewSet for Contact Submission.
    - POST /api/contact/ - Submit contact form (Public)
    - GET /api/contact/ - List submissions (Admin only)
    """
    queryset = ContactSubmission.objects.all()
    serializer_class = ContactSubmissionSerializer
    
    def get_permissions(self):
        if self.action == 'create':
            return [permissions.AllowAny()]
        return [permissions.IsAuthenticated(), permissions.IsAdminUser()]
