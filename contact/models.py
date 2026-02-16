from django.db import models

class ContactSubmission(models.Model):
    STATUS_CHOICES = (
        ('NEW', 'New'),
        ('READ', 'Read'),
        ('CLOSED', 'Closed'),
    )

    name = models.CharField(max_length=255)
    email = models.EmailField()
    phone = models.CharField(max_length=20, blank=True, null=True)
    subject = models.CharField(max_length=255, blank=True, null=True)
    message = models.TextField()
    created_at = models.DateTimeField(auto_now_add=True)
    status = models.CharField(max_length=10, choices=STATUS_CHOICES, default='NEW')

    def __str__(self):
        return f"Contact from {self.name} - {self.email}"
