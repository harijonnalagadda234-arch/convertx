import io
import os
import tempfile
import time
import zipfile
from pathlib import Path
from unittest.mock import patch

from django.core.files.uploadedfile import SimpleUploadedFile
from django.core import signing
from django.core.management import call_command
from django.test import SimpleTestCase, override_settings
from PIL import Image


class TemporaryConversionTests(SimpleTestCase):
    def setUp(self):
        self.temp_root = tempfile.TemporaryDirectory()
        self.addCleanup(self.temp_root.cleanup)
        self.settings_override = override_settings(
            TEMP_CONVERSION_ROOT=Path(self.temp_root.name),
            MEDIA_ROOT=Path(self.temp_root.name) / "media",
            TEMP_FILE_RETENTION_SECONDS=300,
            MAX_UPLOAD_MB=10,
            MAX_TOTAL_UPLOAD_MB=20,
            MAX_UPLOAD_FILES=5,
            MAX_ARCHIVE_ENTRIES=20,
            MAX_ARCHIVE_UNPACKED_MB=1,
        )
        self.settings_override.enable()
        self.addCleanup(self.settings_override.disable)

    @staticmethod
    def png_upload(name="sample.png"):
        image = Image.new("RGB", (20, 20), color="purple")
        data = io.BytesIO()
        image.save(data, format="PNG")
        return SimpleUploadedFile(name, data.getvalue(), content_type="image/png")

    def test_video_tool_page_renders_safe_dimension_defaults(self):
        response = self.client.get("/tool/resize-video/")
        self.assertEqual(response.status_code, 200)
        self.assertContains(response, 'name="width" min="2" max="4096" value="1280"')
        self.assertContains(response, "removed when the download response finishes")

    def test_conversion_streams_output_without_database_history(self):
        response = self.client.post("/process/png-to-jpg/", {"files": self.png_upload()})
        self.assertEqual(response.status_code, 200)
        self.assertTrue(response.streaming)
        self.assertEqual(response["Cache-Control"], "private, no-store")
        temp_directory = next(Path(self.temp_root.name).iterdir())
        self.assertTrue(temp_directory.exists())
        self.assertTrue(b"".join(response.streaming_content).startswith(b"\xff\xd8"))
        response.close()
        self.assertFalse(temp_directory.exists())

    def test_failed_conversion_removes_temporary_input(self):
        with patch("tools.views._convert", side_effect=RuntimeError("conversion failed")):
            response = self.client.post(
                "/process/png-to-jpg/",
                {"files": self.png_upload()},
            )

        self.assertEqual(response.status_code, 400)
        self.assertEqual(list(Path(self.temp_root.name).iterdir()), [])

    def test_mismatched_mime_and_image_content_are_rejected(self):
        upload = SimpleUploadedFile(
            "sample.png",
            b"%PDF-1.7 not a PNG",
            content_type="image/png",
        )
        response = self.client.post("/process/png-to-jpg/", {"files": upload})
        self.assertEqual(response.status_code, 400)
        self.assertEqual(list(Path(self.temp_root.name).iterdir()), [])

    def test_unsigned_download_token_is_not_authorized(self):
        response = self.client.get("/download/not-a-valid-token/")

        self.assertEqual(response.status_code, 404)

    def test_signed_download_stream_removes_legacy_temp_directory(self):
        directory = Path(self.temp_root.name) / ("c" * 32)
        directory.mkdir()
        (directory / ".created").touch()
        filename = ("d" * 32) + ".txt"
        (directory / filename).write_text("temporary result", encoding="utf-8")
        token = signing.dumps(
            {"directory": directory.name, "file": filename, "name": "result.txt"},
            salt="tools.temporary-download",
        )

        response = self.client.get(f"/download/{token}/")
        self.assertEqual(response.status_code, 200)
        self.assertEqual(b"".join(response.streaming_content), b"temporary result")
        response.close()
        self.assertFalse(directory.exists())

    def test_cleanup_command_removes_expired_directories_and_legacy_files(self):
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

        legacy = Path(self.temp_root.name) / "media" / "uploads" / "old-upload.bin"
        legacy.parent.mkdir(parents=True)
        legacy.touch()
        os.utime(legacy, (old_time, old_time))

        call_command("cleanup_files", stdout=io.StringIO())

        self.assertFalse(expired.exists())
        self.assertTrue(current.exists())
        self.assertFalse(legacy.exists())

    def test_zip_path_traversal_is_rejected(self):
        archive = Path(self.temp_root.name) / "unsafe.zip"
        with zipfile.ZipFile(archive, "w") as output:
            output.writestr("../outside.txt", "not safe")
        upload = SimpleUploadedFile(
            "unsafe.zip",
            archive.read_bytes(),
            content_type="application/zip",
        )

        response = self.client.post("/process/extract-zip/", {"files": upload})
        self.assertEqual(response.status_code, 400)
        self.assertNotIn(self.temp_root.name, response.json()["error"])
        self.assertEqual(list(Path(self.temp_root.name).glob("[0-9a-f]" * 32)), [])

    def test_zip_expansion_limit_is_enforced(self):
        source = io.BytesIO()
        with zipfile.ZipFile(source, "w", zipfile.ZIP_DEFLATED) as output:
            output.writestr("large.txt", b"x" * (1024 * 1024 + 1))
        upload = SimpleUploadedFile("large.zip", source.getvalue(), content_type="application/zip")

        response = self.client.post("/process/extract-zip/", {"files": upload})
        self.assertEqual(response.status_code, 400)
        self.assertIn("too large", response.json()["error"].lower())
        self.assertEqual(list(Path(self.temp_root.name).glob("[0-9a-f]" * 32)), [])

    def test_video_resize_rejects_filter_expression_input(self):
        upload = SimpleUploadedFile(
            "video.mp4",
            b"\x00\x00\x00\x18ftypisom",
            content_type="video/mp4",
        )
        with patch("tools.views._run_ffmpeg") as run_ffmpeg:
            response = self.client.post(
                "/process/resize-video/",
                {"files": upload, "width": "640,drawtext=textfile=/private", "height": "480"},
            )

        self.assertEqual(response.status_code, 400)
        run_ffmpeg.assert_not_called()
        self.assertEqual(list(Path(self.temp_root.name).glob("[0-9a-f]" * 32)), [])

    def test_valid_zip_extract_streams_safe_members(self):
        source = io.BytesIO()
        with zipfile.ZipFile(source, "w") as output:
            output.writestr("folder/readme.txt", "safe content")
        upload = SimpleUploadedFile("files.zip", source.getvalue(), content_type="application/zip")

        response = self.client.post("/process/extract-zip/", {"files": upload})
        self.assertEqual(response.status_code, 200)
        converted = io.BytesIO(b"".join(response.streaming_content))
        with zipfile.ZipFile(converted) as output:
            self.assertEqual(output.namelist(), ["readme.txt"])
            self.assertEqual(output.read("readme.txt"), b"safe content")
        response.close()
