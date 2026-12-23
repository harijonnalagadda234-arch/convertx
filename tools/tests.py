import io
import os
import subprocess
import tarfile
import tempfile
import time
import zipfile
from pathlib import Path
from types import SimpleNamespace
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


class RegisteredToolSmokeTests(SimpleTestCase):
    unavailable_tools = {
        "html-to-pdf",
        "doc-to-docx",
        "docx-to-doc",
        "doc-to-pdf",
        "docx-to-pdf",
        "xlsx-to-pdf",
        "pptx-to-pdf",
        "txt-to-pdf",
        "rtf-to-pdf",
        "extract-rar",
    }

    def setUp(self):
        self.temp_root = tempfile.TemporaryDirectory()
        self.addCleanup(self.temp_root.cleanup)
        self.root = Path(self.temp_root.name)

    def _fixtures(self):
        import pymupdf
        import py7zr
        import pillow_heif
        from docx import Document
        from openpyxl import Workbook
        from PIL import Image

        pillow_heif.register_heif_opener()
        fixtures = {}

        pdf_path = self.root / "sample.pdf"
        pdf = pymupdf.open()
        for page_number in range(2):
            page = pdf.new_page()
            page.insert_text((72, 72), f"ConvertX test page {page_number + 1}")
        pdf.save(pdf_path)
        pdf.close()
        fixtures["pdf"] = pdf_path

        image_paths = {}
        for extension, image_format in (
            ("jpg", "JPEG"), ("png", "PNG"), ("webp", "WEBP"),
            ("bmp", "BMP"), ("tif", "TIFF"), ("heic", "HEIF"),
        ):
            path = self.root / f"sample.{extension}"
            Image.new("RGB", (32, 24), color=(180, 90, 60)).save(path, format=image_format)
            image_paths[extension] = path
        fixtures["images"] = image_paths

        text_path = self.root / "sample.txt"
        text_path.write_text("ConvertX test data\n", encoding="utf-8")
        fixtures["txt"] = text_path

        docx_path = self.root / "sample.docx"
        document = Document()
        document.add_paragraph("ConvertX document test")
        document.save(docx_path)
        fixtures["docx"] = docx_path

        xlsx_path = self.root / "sample.xlsx"
        workbook = Workbook()
        worksheet = workbook.active
        worksheet.append(["name", "value"])
        worksheet.append(["sample", 1])
        workbook.save(xlsx_path)
        fixtures["xlsx"] = xlsx_path

        csv_path = self.root / "sample.csv"
        csv_path.write_text("name,value\nsample,1\n", encoding="utf-8")
        fixtures["csv"] = csv_path

        json_path = self.root / "sample.json"
        json_path.write_text('[{"name":"sample","value":1}]', encoding="utf-8")
        fixtures["json"] = json_path

        xml_path = self.root / "sample.xml"
        xml_path.write_text(
            "<rows><row><name>sample</name><value>1</value></row></rows>",
            encoding="utf-8",
        )
        fixtures["xml"] = xml_path

        archive_input = self.root / "archive-input"
        archive_input.mkdir()
        archive_member = archive_input / "readme.txt"
        archive_member.write_text("safe archive data\n", encoding="utf-8")
        zip_path = self.root / "sample.zip"
        with zipfile.ZipFile(zip_path, "w") as archive:
            archive.write(archive_member, "folder/readme.txt")
        fixtures["zip"] = zip_path

        tar_path = self.root / "sample.tar"
        with tarfile.open(tar_path, "w") as archive:
            archive.add(archive_member, arcname="folder/readme.txt")
        fixtures["tar"] = tar_path

        targz_path = self.root / "sample.tar.gz"
        with tarfile.open(targz_path, "w:gz") as archive:
            archive.add(archive_member, arcname="folder/readme.txt")
        fixtures["targz"] = targz_path

        seven_zip_path = self.root / "sample.7z"
        with py7zr.SevenZipFile(seven_zip_path, "w") as archive:
            archive.write(archive_member, "folder/readme.txt")
        fixtures["7z"] = seven_zip_path
        return fixtures

    @staticmethod
    def _local_file(path):
        return SimpleNamespace(path=str(path), name=path.name)

    def _assert_valid_output(self, path):
        self.assertTrue(path.is_file())
        self.assertGreater(path.stat().st_size, 0)
        suffix = path.suffix.lower()
        if suffix == ".pdf":
            import pymupdf

            with pymupdf.open(path) as output:
                self.assertGreater(len(output), 0)
        elif suffix in {".jpg", ".jpeg", ".png", ".webp"}:
            with Image.open(path) as output:
                output.verify()
            with Image.open(path) as output:
                self.assertGreater(output.width * output.height, 0)
        elif suffix in {".zip", ".docx", ".pptx", ".xlsx"}:
            with zipfile.ZipFile(path) as output:
                self.assertIsNone(output.testzip())
                self.assertTrue(output.namelist())
            if suffix == ".docx":
                from docx import Document

                Document(path)
            elif suffix == ".pptx":
                from pptx import Presentation

                self.assertGreater(len(Presentation(path).slides), 0)
            elif suffix == ".xlsx":
                from openpyxl import load_workbook

                workbook = load_workbook(path, read_only=True)
                self.addCleanup(workbook.close)
                self.assertTrue(workbook.sheetnames)
        elif suffix in {".tar", ".gz"}:
            mode = "r:gz" if suffix == ".gz" else "r:"
            with tarfile.open(path, mode) as output:
                self.assertTrue(output.getmembers())
        elif suffix == ".json":
            import json

            with path.open(encoding="utf-8") as output:
                json.load(output)
        elif suffix == ".xml":
            import xml.etree.ElementTree as element_tree

            element_tree.parse(path)
        elif suffix == ".csv":
            import csv

            with path.open(encoding="utf-8-sig", newline="") as output:
                self.assertTrue(list(csv.reader(output)))
        elif suffix in {".html", ".txt"}:
            self.assertTrue(path.read_text(encoding="utf-8").strip())

    def test_all_locally_runnable_registered_tools_produce_output(self):
        from tools.views import TOOLS, _convert

        fixtures = self._fixtures()
        images = fixtures["images"]
        inputs = {}

        for tool in TOOLS:
            slug = tool["slug"]
            if slug in self.unavailable_tools or tool["category"] in {"Audio", "Video"}:
                continue
            if tool["category"] == "PDF":
                inputs[slug] = [fixtures["pdf"]]
            elif tool["category"] == "Image":
                extension = {
                    "jpg-to-png": "jpg", "jpg-to-webp": "jpg",
                    "png-to-webp": "png", "png-to-jpg": "png",
                    "webp-to-jpg": "webp", "webp-to-png": "webp",
                    "bmp-to-jpg": "bmp", "bmp-to-png": "bmp",
                    "tiff-to-jpg": "tif", "tiff-to-png": "tif",
                    "heic-to-jpg": "heic",
                    "image-to-pdf": "jpg", "multiple-images-to-pdf": "jpg",
                    "merge-images": "jpg", "combine-images-horizontal": "jpg",
                    "combine-images-vertical": "jpg",
                    "qr-to-png": "txt",
                }.get(slug, "png")
                inputs[slug] = [fixtures["txt"] if extension == "txt" else images[extension]]
            elif tool["category"] == "Document":
                extension = {
                    "docx-to-text": "docx", "docx-to-html": "docx",
                    "xlsx-to-csv": "xlsx", "csv-to-xlsx": "csv",
                    "csv-to-json": "csv", "json-to-csv": "json",
                }[slug]
                inputs[slug] = [fixtures[extension]]
            elif tool["category"] == "Data":
                extension = {
                    "json-to-xml": "json", "xml-to-json": "xml",
                    "xml-to-csv": "xml", "csv-to-xml": "csv",
                }[slug]
                inputs[slug] = [fixtures[extension]]
            elif tool["category"] == "Archive":
                extension = {
                    "extract-zip": "zip", "extract-tar": "tar",
                    "extract-targz": "targz", "extract-7z": "7z",
                }.get(slug)
                inputs[slug] = [fixtures[extension]] if extension else [fixtures["txt"]]

        inputs["merge-pdf"] = [fixtures["pdf"], fixtures["pdf"]]
        inputs["images-to-pdf"] = [images["jpg"], images["png"]]
        inputs["multiple-images-to-pdf"] = [images["jpg"], images["png"]]
        for slug in ("merge-images", "combine-images-horizontal", "combine-images-vertical"):
            inputs[slug] = [images["jpg"], images["png"]]
        for slug in ("create-zip", "create-tar", "create-targz", "compress-files"):
            inputs[slug] = [fixtures["txt"], fixtures["json"]]

        registered = {tool["slug"] for tool in TOOLS}
        expected = registered - self.unavailable_tools - {
            tool["slug"] for tool in TOOLS if tool["category"] in {"Audio", "Video"}
        }
        self.assertEqual(set(inputs), expected)

        post_by_slug = {
            "compress-pdf": {"target_mb": "10"},
            "watermark-pdf": {"watermark": "TEST"},
            "protect-pdf": {"password": "test-password"},
            "remove-pdf-pages": {"pages": "1"},
            "extract-pdf-pages": {"pages": "1"},
            "compress-image": {"output_format": "WEBP"},
        }
        for slug in sorted(expected):
            with self.subTest(tool=slug):
                output_dir = self.root / f"out-{slug}"
                output_dir.mkdir()
                sources = [self._local_file(path) for path in inputs[slug]]
                result = _convert(slug, sources, output_dir, SimpleNamespace(
                    POST=post_by_slug.get(slug, {})
                ))
                with self.subTest(output=result.name):
                    self._assert_valid_output(result)

    def test_ffmpeg_tools_produce_readable_media_outputs(self):
        import json

        from tools.dependencies import resolve_executable
        from tools.views import TOOLS, _convert

        ffmpeg = resolve_executable("FFMPEG_BINARY", ("ffmpeg", "ffmpeg.exe"))
        ffprobe = resolve_executable("FFPROBE_BINARY", ("ffprobe", "ffprobe.exe"))
        if not ffmpeg or not ffprobe:
            self.skipTest("FFmpeg and FFprobe are required for media conversion smoke tests.")

        def generate(arguments):
            result = subprocess.run(
                [ffmpeg, "-nostdin", "-hide_banner", "-loglevel", "error", "-y", *arguments],
                capture_output=True,
                text=True,
                timeout=60,
                check=False,
            )
            self.assertEqual(result.returncode, 0, result.stderr)

        base_video = self.root / "source.mp4"
        generate([
            "-f", "lavfi", "-i", "color=c=red:s=64x64:r=5:d=1",
            "-f", "lavfi", "-i", "sine=frequency=1000:duration=1",
            "-shortest", "-c:v", "libx264", "-pix_fmt", "yuv420p",
            "-c:a", "aac", str(base_video),
        ])
        video_inputs = {"mp4": base_video}
        for extension, codecs in {
            "mov": ("libx264", "aac"),
            "avi": ("mpeg4", "libmp3lame"),
            "mkv": ("libx264", "aac"),
            "webm": ("libvpx-vp9", "libopus"),
        }.items():
            path = self.root / f"source.{extension}"
            generate([
                "-i", str(base_video), "-c:v", codecs[0], "-c:a", codecs[1], str(path),
            ])
            video_inputs[extension] = path

        audio_inputs = {}
        for extension, codec_args in {
            "wav": ["-c:a", "pcm_s16le"],
            "mp3": ["-c:a", "libmp3lame"],
            "m4a": ["-c:a", "aac"],
            "flac": ["-c:a", "flac"],
            "aac": ["-c:a", "aac", "-f", "adts"],
        }.items():
            path = self.root / f"source.{extension}"
            generate(["-i", str(base_video), "-vn", *codec_args, str(path)])
            audio_inputs[extension] = path

        video_source_by_tool = {
            "mov-to-mp4": "mov",
            "avi-to-mp4": "avi",
            "mkv-to-mp4": "mkv",
            "webm-to-mp4": "webm",
        }
        audio_source_by_tool = {
            "wav-to-mp3": "wav",
            "mp3-to-wav": "mp3",
            "m4a-to-mp3": "m4a",
            "flac-to-mp3": "flac",
            "aac-to-mp3": "aac",
            "mp3-to-aac": "mp3",
            "compress-audio": "mp3",
            "trim-audio": "mp3",
            "audio-to-mp3": "wav",
        }
        post_by_tool = {
            "trim-audio": {"start": "0", "end": "00:00:00.5"},
            "trim-video": {"start": "0", "end": "00:00:00.5"},
            "video-thumbnail": {"timestamp": "00:00:00.2"},
            "compress-audio": {"bitrate": "96k"},
        }
        media_tools = [
            tool for tool in TOOLS if tool["category"] in {"Audio", "Video"}
        ]
        self.assertEqual(len(media_tools), 23)
        for tool in media_tools:
            slug = tool["slug"]
            if slug in audio_source_by_tool:
                source = audio_inputs[audio_source_by_tool[slug]]
            else:
                source = video_inputs[video_source_by_tool.get(slug, "mp4")]
            with self.subTest(tool=slug):
                output_dir = self.root / f"out-{slug}"
                output_dir.mkdir()
                result = _convert(
                    slug,
                    [self._local_file(source)],
                    output_dir,
                    SimpleNamespace(POST=post_by_tool.get(slug, {})),
                )
                self.assertTrue(result.is_file(), f"{slug} did not create an output")
                self.assertGreater(result.stat().st_size, 0, f"{slug} created empty output")
                checked = subprocess.run(
                    [
                        ffprobe, "-v", "error", "-show_entries", "stream=codec_type",
                        "-of", "json", str(result),
                    ],
                    capture_output=True,
                    text=True,
                    timeout=30,
                    check=False,
                )
                self.assertEqual(checked.returncode, 0, checked.stderr)
                self.assertTrue(json.loads(checked.stdout)["streams"], f"{slug} output has no streams")

    def test_libreoffice_tools_produce_openable_outputs(self):
        from tools.dependencies import resolve_executable
        from tools.views import _convert
        from docx import Document
        from openpyxl import Workbook
        from pptx import Presentation
        from pptx.util import Inches
        import pymupdf

        soffice = resolve_executable(
            "LIBREOFFICE_BINARY",
            ("soffice", "soffice.exe", "libreoffice", "libreoffice.exe"),
        )
        if not soffice:
            self.skipTest("LibreOffice is required for Office conversion smoke tests.")

        docx_path = self.root / "sample.docx"
        document = Document()
        document.add_paragraph("ConvertX LibreOffice smoke test")
        document.save(docx_path)

        doc_source_dir = self.root / "doc-source"
        doc_source_dir.mkdir()
        profile = self.root / "lo-source-profile"
        generated_doc = subprocess.run(
            [
                soffice, "--headless", f"-env:UserInstallation={profile.as_uri()}",
                "--convert-to", "doc", "--outdir", str(doc_source_dir), str(docx_path),
            ],
            capture_output=True,
            text=True,
            timeout=60,
            check=False,
        )
        self.assertEqual(generated_doc.returncode, 0, generated_doc.stderr)
        doc_path = doc_source_dir / "sample.doc"
        self.assertTrue(doc_path.is_file())

        xlsx_path = self.root / "sample.xlsx"
        workbook = Workbook()
        workbook.active.append(["name", "value"])
        workbook.active.append(["smoke", 1])
        workbook.save(xlsx_path)

        pptx_path = self.root / "sample.pptx"
        presentation = Presentation()
        slide = presentation.slides.add_slide(presentation.slide_layouts[6])
        slide.shapes.add_textbox(Inches(1), Inches(1), Inches(5), Inches(1)).text = (
            "ConvertX LibreOffice smoke test"
        )
        presentation.save(pptx_path)

        txt_path = self.root / "sample.txt"
        txt_path.write_text("ConvertX LibreOffice smoke test\n", encoding="utf-8")
        rtf_path = self.root / "sample.rtf"
        rtf_path.write_text(
            r"{\rtf1\ansi ConvertX LibreOffice smoke test}",
            encoding="ascii",
        )
        html_path = self.root / "sample.html"
        html_path.write_text(
            "<html><body>ConvertX LibreOffice smoke test</body></html>",
            encoding="utf-8",
        )

        sources = {
            "html-to-pdf": html_path,
            "doc-to-docx": doc_path,
            "docx-to-doc": docx_path,
            "doc-to-pdf": doc_path,
            "docx-to-pdf": docx_path,
            "xlsx-to-pdf": xlsx_path,
            "pptx-to-pdf": pptx_path,
            "txt-to-pdf": txt_path,
            "rtf-to-pdf": rtf_path,
        }
        self.assertEqual(len(sources), 9)
        for slug, source in sources.items():
            with self.subTest(tool=slug):
                output_dir = self.root / f"out-{slug}"
                output_dir.mkdir()
                result = _convert(
                    slug,
                    [self._local_file(source)],
                    output_dir,
                    SimpleNamespace(POST={}),
                )
                self.assertTrue(result.is_file(), f"{slug} did not create an output")
                self.assertGreater(result.stat().st_size, 0, f"{slug} created empty output")
                if result.suffix.lower() == ".pdf":
                    with pymupdf.open(result) as output:
                        self.assertGreater(len(output), 0, f"{slug} PDF has no pages")
                elif result.suffix.lower() == ".docx":
                    Document(result)
                elif result.suffix.lower() == ".doc":
                    readable_doc = subprocess.run(
                        [
                            soffice, "--headless",
                            f"-env:UserInstallation={(output_dir / 'read-profile').as_uri()}",
                            "--convert-to", "pdf", "--outdir", str(output_dir), str(result),
                        ],
                        capture_output=True,
                        text=True,
                        timeout=60,
                        check=False,
                    )
                    self.assertEqual(readable_doc.returncode, 0, readable_doc.stderr)
                    verified_doc = output_dir / f"{result.stem}.pdf"
                    self.assertTrue(verified_doc.is_file())
                    with pymupdf.open(verified_doc) as output:
                        self.assertGreater(len(output), 0)

    @override_settings(FFMPEG_BINARY="convertx-missing-ffmpeg")
    @patch("tools.dependencies.shutil.which", return_value=None)
    def test_audio_and_video_routes_report_missing_ffmpeg(self, which):
        from tools.views import TOOLS, _convert

        media_tools = [
            tool for tool in TOOLS if tool["category"] in {"Audio", "Video"}
        ]
        self.assertEqual(len(media_tools), 23)
        source = SimpleNamespace(path="missing-media-input", name="sample.mp4")
        for tool in media_tools:
            with self.subTest(tool=tool["slug"]):
                output_dir = self.root / f"out-{tool['slug']}"
                output_dir.mkdir()
                with self.assertRaisesRegex(RuntimeError, "FFmpeg is not available"):
                    _convert(
                        tool["slug"], [source], output_dir, SimpleNamespace(POST={})
                    )
        self.assertTrue(which.called)

    @override_settings(LIBREOFFICE_BINARY="convertx-missing-soffice")
    @patch("tools.dependencies.shutil.which", return_value=None)
    def test_office_and_html_to_pdf_routes_report_missing_libreoffice(self, which):
        from tools.views import _convert

        slugs = self.unavailable_tools - {"extract-rar"}
        source = SimpleNamespace(path="missing-document-input", name="sample.docx")
        for slug in sorted(slugs):
            with self.subTest(tool=slug):
                output_dir = self.root / f"out-{slug}"
                output_dir.mkdir()
                with self.assertRaisesRegex(RuntimeError, "LibreOffice is not available"):
                    _convert(slug, [source], output_dir, SimpleNamespace(POST={}))
        self.assertTrue(which.called)

    @override_settings(UNRAR_BINARY="convertx-missing-unrar")
    @patch("tools.dependencies.shutil.which", return_value=None)
    def test_rar_route_reports_missing_extractor(self, which):
        from tools.views import _convert

        output_dir = self.root / "out-rar"
        output_dir.mkdir()
        source = SimpleNamespace(path="missing.rar", name="sample.rar")
        with self.assertRaisesRegex(RuntimeError, "UnRAR-compatible executable"):
            _convert("extract-rar", [source], output_dir, SimpleNamespace(POST={}))
        self.assertTrue(which.called)

    def test_configured_executable_path_can_contain_spaces(self):
        from tools.dependencies import resolve_executable

        executable = self.root / "converter tools" / "ffmpeg.exe"
        executable.parent.mkdir()
        executable.write_bytes(b"test executable path")
        with override_settings(FFMPEG_BINARY=str(executable)):
            self.assertEqual(
                resolve_executable("FFMPEG_BINARY", ("ffmpeg",)),
                str(executable.resolve()),
            )

    def test_rar_executable_selection_supports_sevenzip(self):
        from tools.dependencies import configure_rar_extractor

        calls = []
        fake_rarfile = SimpleNamespace(
            UNRAR_TOOL="unrar",
            UNAR_TOOL="unar",
            BSDTAR_TOOL="bsdtar",
            SEVENZIP_TOOL="7z",
            SEVENZIP2_TOOL="7zz",
            RarCannotExec=RuntimeError,
            tool_setup=lambda **kwargs: calls.append(kwargs),
        )
        executable = r"C:\Program Files\7-Zip\7z.exe"
        configure_rar_extractor(fake_rarfile, executable)
        self.assertEqual(fake_rarfile.SEVENZIP_TOOL, executable)
        self.assertEqual(len(calls), 1)
        self.assertTrue(calls[0]["sevenzip"])
        self.assertFalse(calls[0]["unrar"])

    @patch("tools.views.resolve_executable", return_value="C:\\tools\\ffmpeg.exe")
    @patch("tools.views.subprocess.run")
    def test_ffmpeg_runs_without_a_shell_and_uses_argument_list(self, run, resolve):
        from tools.views import _run_ffmpeg

        run.return_value.returncode = 0
        _run_ffmpeg(["-i", "input with spaces.mp4", "output file.mp4"])
        command = run.call_args.args[0]
        self.assertEqual(command[0], "C:\\tools\\ffmpeg.exe")
        self.assertIn("-nostdin", command)
        self.assertNotIn("shell", run.call_args.kwargs)
        resolve.assert_called_once()

    @patch(
        "tools.views.resolve_executable",
        side_effect=lambda *args: {
            "FFMPEG_BINARY": "ffmpeg",
            "FFPROBE_BINARY": "ffprobe",
        }.get(args[0]),
    )
    @patch("tools.views.subprocess.run")
    def test_ffprobe_checks_a_generated_media_output(self, run, resolve):
        from tools.views import _run_ffmpeg

        output = self.root / "output.mp4"
        output.write_bytes(b"media output")
        run.side_effect = [
            SimpleNamespace(returncode=0, stdout="", stderr=""),
            SimpleNamespace(
                returncode=0,
                stdout='{"streams":[{"codec_type":"video"}]}',
                stderr="",
            ),
        ]
        _run_ffmpeg(["-i", "input.mp4", str(output)])
        self.assertEqual(run.call_count, 2)
        self.assertEqual(run.call_args_list[1].args[0][0], "ffprobe")
        self.assertEqual(resolve.call_count, 2)

    @patch("tools.views.resolve_executable", return_value="ffmpeg")
    @patch("tools.views.subprocess.run", side_effect=subprocess.TimeoutExpired("ffmpeg", 600))
    def test_ffmpeg_timeout_is_reported_as_processing_error(self, run, resolve):
        from tools.views import _run_ffmpeg

        with self.assertRaisesRegex(RuntimeError, "600-second"):
            _run_ffmpeg(["-i", "input.mp4", "output.mp4"])
        run.assert_called_once()
        resolve.assert_called_once()

    def test_converter_status_command_reports_missing_optional_binaries(self):
        output = io.StringIO()
        call_command("check_converters", stdout=output)
        for name in ("FFmpeg:", "FFprobe:", "LibreOffice:", "RAR extractor:"):
            self.assertIn(name, output.getvalue())
