from django.core.management.base import BaseCommand

from tools.dependencies import converter_executables


class Command(BaseCommand):
    help = "Report which optional conversion executables are available."

    def handle(self, *args, **options):
        del args, options
        for name, executable in converter_executables().items():
            if executable:
                self.stdout.write(self.style.SUCCESS(f"{name}: {executable}"))
            else:
                self.stdout.write(self.style.WARNING(f"{name}: not found"))
        self.stdout.write(
            "Missing executables disable only the conversion tools that require them."
        )
