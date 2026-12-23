from django.contrib import admin
from .models import ConversionJob

@admin.register(ConversionJob)
class ConversionJobAdmin(admin.ModelAdmin):
    list_display = ("id", "tool", "original_name", "status", "created_at")
    list_filter = ("tool", "status", "created_at")
    search_fields = ("original_name", "output_name", "id")
    readonly_fields = ("id", "created_at", "completed_at")
