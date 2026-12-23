# ConvertX Dependency and Tool Verification

**Verification date:** 2026-12-24  
**Environment:** Windows, Python 3.12.10, project `.venv`

## Summary

- **PASS:** 92 of 93 registered conversion tools were exercised with generated files; outputs were checked as valid/openable.
- **NOT VERIFIED:** RAR extraction could not be exercised because the repository contains no valid `.rar` fixture. 7-Zip is installed and is configured as the RAR-compatible extractor, but executable presence alone does not verify extraction.
- **PASS:** Required Python packages import successfully and `pip check` reports no broken requirements.
- **PASS:** FFmpeg, FFprobe, LibreOffice, 7-Zip, Django system checks, and read-only MySQL connectivity were verified.
- No migration was applied. `tools.0002_delete_conversionjob` remains pending because it deletes the legacy conversion-history table and could remove existing records.
- No Git push was performed.

## Dependency verification

| Dependency | Status | Evidence |
| --- | --- | --- |
| Python | PASS | Project virtual environment reports Python 3.12.10. |
| Project Python packages | PASS | Imports for all packages in `requirements.txt` succeeded; `.venv\Scripts\python.exe -m pip check` reported no broken requirements. |
| FFmpeg | PASS | WinGet-installed FFmpeg 9.1; resolved by `check_converters`; used by all 23 media smoke conversions. |
| FFprobe | PASS | WinGet-installed FFprobe 9.1; resolved by `check_converters`; validated each generated audio/video output. |
| LibreOffice | PASS | Installed at `C:\Program Files\LibreOffice\program\soffice.exe`; executed conversions and reopened generated DOC output. |
| 7-Zip | PASS | Installed at `C:\Program Files\7-Zip\7z.exe`; executable responds successfully and is resolved as the configured RAR-compatible extractor. |
| RAR extraction with a real archive | NOT VERIFIED | No `.rar` test fixture exists in the project; 7-Zip cannot create RAR archives. |
| MySQL service and Django settings | PASS | Django's configured connection executed read-only `SELECT 1` successfully. |
| Django checks | PASS | `python manage.py check` reported no issues. |
| Migration plan | NOT APPLIED | All migrations are applied except `tools.0002_delete_conversionjob`; its `DeleteModel` operation was not run. |

## Conversion-tool results

`PASS` means a generated test input produced a non-empty output that was parsed, opened by its format library, or (for FFmpeg outputs) successfully inspected by FFprobe. `NOT VERIFIED` means no valid input fixture was available; it is not a passing result.

### PDF (20)

| Tool | Status |
| --- | --- |
| `pdf-to-jpg` | PASS |
| `pdf-to-png` | PASS |
| `pdf-to-docx` | PASS |
| `pdf-to-text` | PASS |
| `pdf-to-excel` | PASS |
| `pdf-to-powerpoint` | PASS |
| `pdf-to-html` | PASS |
| `merge-pdf` | PASS |
| `split-pdf` | PASS |
| `compress-pdf` | PASS |
| `rotate-pdf` | PASS |
| `watermark-pdf` | PASS |
| `protect-pdf` | PASS |
| `unlock-pdf` | PASS |
| `organize-pdf` | PASS |
| `remove-pdf-pages` | PASS |
| `extract-pdf-pages` | PASS |
| `pdf-to-zip` | PASS |
| `html-to-pdf` | PASS |
| `images-to-pdf` | PASS |

### Image (23)

| Tool | Status |
| --- | --- |
| `jpg-to-png` | PASS |
| `png-to-webp` | PASS |
| `png-to-jpg` | PASS |
| `webp-to-jpg` | PASS |
| `webp-to-png` | PASS |
| `jpg-to-webp` | PASS |
| `bmp-to-jpg` | PASS |
| `bmp-to-png` | PASS |
| `tiff-to-jpg` | PASS |
| `tiff-to-png` | PASS |
| `heic-to-jpg` | PASS |
| `image-to-pdf` | PASS |
| `multiple-images-to-pdf` | PASS |
| `merge-images` | PASS |
| `combine-images-horizontal` | PASS |
| `combine-images-vertical` | PASS |
| `resize-image` | PASS |
| `crop-image` | PASS |
| `rotate-image` | PASS |
| `flip-image` | PASS |
| `compress-image` | PASS |
| `image-metadata` | PASS |
| `qr-to-png` | PASS |

### Document (14)

| Tool | Status |
| --- | --- |
| `docx-to-pdf` | PASS |
| `doc-to-docx` | PASS |
| `docx-to-doc` | PASS |
| `doc-to-pdf` | PASS |
| `docx-to-text` | PASS |
| `docx-to-html` | PASS |
| `xlsx-to-csv` | PASS |
| `csv-to-xlsx` | PASS |
| `xlsx-to-pdf` | PASS |
| `pptx-to-pdf` | PASS |
| `txt-to-pdf` | PASS |
| `rtf-to-pdf` | PASS |
| `csv-to-json` | PASS |
| `json-to-csv` | PASS |

### Data (4)

| Tool | Status |
| --- | --- |
| `json-to-xml` | PASS |
| `xml-to-json` | PASS |
| `xml-to-csv` | PASS |
| `csv-to-xml` | PASS |

### Audio (10)

| Tool | Status |
| --- | --- |
| `wav-to-mp3` | PASS |
| `mp3-to-wav` | PASS |
| `m4a-to-mp3` | PASS |
| `flac-to-mp3` | PASS |
| `aac-to-mp3` | PASS |
| `mp3-to-aac` | PASS |
| `compress-audio` | PASS |
| `trim-audio` | PASS |
| `video-to-audio` | PASS |
| `audio-to-mp3` | PASS |

### Video (13)

| Tool | Status |
| --- | --- |
| `mp4-to-avi` | PASS |
| `mp4-to-webm` | PASS |
| `mp4-to-mov` | PASS |
| `mov-to-mp4` | PASS |
| `avi-to-mp4` | PASS |
| `mkv-to-mp4` | PASS |
| `webm-to-mp4` | PASS |
| `video-to-mp3` | PASS |
| `video-to-gif` | PASS |
| `compress-video` | PASS |
| `resize-video` | PASS |
| `trim-video` | PASS |
| `video-thumbnail` | PASS |

### Archive (9)

| Tool | Status |
| --- | --- |
| `create-zip` | PASS |
| `extract-zip` | PASS |
| `create-tar` | PASS |
| `extract-tar` | PASS |
| `create-targz` | PASS |
| `extract-targz` | PASS |
| `extract-7z` | PASS |
| `extract-rar` | NOT VERIFIED |
| `compress-files` | PASS |

## Tests and checks run

WinGet installation commands:

```powershell
winget install --id Gyan.FFmpeg --exact --source winget --silent --accept-source-agreements --accept-package-agreements --disable-interactivity
winget install --id TheDocumentFoundation.LibreOffice --exact --source winget --silent --accept-source-agreements --accept-package-agreements --disable-interactivity
winget install --id 7zip.7zip --exact --source winget --silent --accept-source-agreements --accept-package-agreements --disable-interactivity
```

Verification commands:

- `.venv\Scripts\python.exe manage.py check_converters`
- `.venv\Scripts\python.exe manage.py check`
- `.venv\Scripts\python.exe manage.py test --verbosity 2`
- `.venv\Scripts\python.exe manage.py test tools.tests.RegisteredToolSmokeTests.test_all_locally_runnable_registered_tools_produce_output`
- `.venv\Scripts\python.exe manage.py test tools.tests.RegisteredToolSmokeTests.test_ffmpeg_tools_produce_readable_media_outputs`
- `.venv\Scripts\python.exe manage.py test tools.tests.RegisteredToolSmokeTests.test_libreoffice_tools_produce_openable_outputs`
- `.venv\Scripts\python.exe -m pip check`
- Explicit imports of every package in `requirements.txt`
- Django-configured MySQL `SELECT 1` (read-only)
- `.venv\Scripts\python.exe manage.py showmigrations --plan` (read-only; no migration applied)

The full suite completed successfully: **23 tests passed** (including 60 local-format, 23 FFmpeg/FFprobe, and nine LibreOffice smoke conversions). RAR extraction is the only registered tool not verified. The test runner skipped database setup because these tests do not require a database; the separate MySQL probe was read-only. No database rows were changed.
