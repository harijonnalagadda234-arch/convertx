import io
import os
import tempfile
import time
from pathlib import Path
from unittest.mock import patch

from django.core.files.uploadedfile import SimpleUploadedFile
from django.core.management import call_command
from django.test import SimpleTestCase, override_settings
from PIL import Image

from .models import ConversionJob


class TemporaryConversionTests(SimpleTestCase):
    def setUp(self):
        self.temp_root = tempfile.TemporaryDirectory()
        self.addCleanup(self.temp_root.cleanup)
        self.settings_override = override_settings(
            TEMP_CONVERSION_ROOT=Path(self.temp_root.name),
            TEMP_FILE_RETENTION_SECONDS=300,
            MAX_UPLOAD_MB=10,
            MAX_TOTAL_UPLOAD_MB=20,
            MAX_UPLOAD_FILES=5,
        )
        self.settings_override.enable()
        self.addCleanup(self.settings_override.disable)

    @staticmethod
    def png_upload(name="sample.png"):
        image = Image.new("RGB", (20, 20), color="purple")
        data = io.BytesIO()
        image.save(data, format="PNG")
        return SimpleUploadedFile(name, data.getvalue(), content_type="image/png")

    def test_conversion_and_download_do_not_create_database_history(self):
        with patch.object(ConversionJob.objects, "create", side_effect=AssertionError("conversion must not create database jobs")):
            response = self.client.post(
                "/process/png-to-jpg/",
                {"files": self.png_upload()},
            )

        self.assertEqual(response.status_code, 200)
        result = response.json()
        self.assertEqual(result["status"], "completed")

        download = self.client.get(result["download_url"])
        self.assertEqual(download.status_code, 200)
        token = result["download_url"].rsplit("/", 2)[-2]
        from django.core import signing
        payload = signing.loads(token, salt="tools.temporary-download")
        temp_directory = Path(self.temp_root.name) / payload["directory"]
        self.assertTrue(temp_directory.exists())
        self.assertTrue(b"\xff\xd8" in b"".join(download.streaming_content))
        download.close()
        self.assertFalse(temp_directory.exists())

    def test_failed_conversion_removes_temporary_input(self):
        with patch("tools.views._convert", side_effect=RuntimeError("conversion failed")):
            response = self.client.post(
                "/process/png-to-jpg/",
                {"files": self.png_upload()},
            )

        self.assertEqual(response.status_code, 400)
        self.assertEqual(list(Path(self.temp_root.name).iterdir()), [])

    def test_unsigned_download_token_is_not_authorized(self):
        response = self.client.get("/download/not-a-valid-token/")

        self.assertEqual(response.status_code, 404)

    def test_cleanup_command_removes_expired_directories_only(self):
        root = Path(self.temp_root.name)
        expired = root / ("a" * 32)
        current = root / ("b" * 32)
        expired.mkdir()
        current.mkdir()
        expired_marker = expired / ".created"
        current_marker = current / ".created"
        expired_marker.touch()
        current_marker.touch()
        old_time = time.time() - 301
        os.utime(expired_marker, (old_time, old_time))

        call_command("cleanup_files", stdout=io.StringIO())

        self.assertFalse(expired.exists())
        self.assertTrue(current.exists())
