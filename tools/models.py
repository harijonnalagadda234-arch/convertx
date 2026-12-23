import uuid
from django.db import models

class ConversionJob(models.Model):
    """Legacy schema retained for existing deployments; conversions no longer create rows."""

    STATUS_CHOICES = [
        ("processing", "Processing"),
        ("completed", "Completed"),
        ("failed", "Failed"),
    ]
    id = models.UUIDField(primary_key=True, default=uuid.uuid4, editable=False)
    tool = models.CharField(max_length=80)
    original_name = models.CharField(max_length=255)
    output_name = models.CharField(max_length=255, blank=True)
    input_file = models.FileField(upload_to="uploads/%Y/%m/%d/")
    output_file = models.FileField(upload_to="converted/%Y/%m/%d/", blank=True)
    status = models.CharField(max_length=20, choices=STATUS_CHOICES, default="processing")
    error_message = models.TextField(blank=True)
    created_at = models.DateTimeField(auto_now_add=True)
    completed_at = models.DateTimeField(null=True, blank=True)

    class Meta:
        ordering = ["-created_at"]

    def __str__(self):
        return f"{self.tool} - {self.original_name} ({self.status})"
