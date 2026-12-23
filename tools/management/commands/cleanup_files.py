from django.core.management.base import BaseCommand
from tools.views import cleanup_expired_temp_dirs

class Command(BaseCommand):
    help = "Delete abandoned ConvertX temporary conversion files older than the retention limit."

    def handle(self, *args, **options):
        count = cleanup_expired_temp_dirs()
        self.stdout.write(self.style.SUCCESS(f"Removed {count} expired temporary and legacy conversion files."))
