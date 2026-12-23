# ConvertX

**A practical, all-in-one file conversion and compression platform built with Django.**

[![Python 3.11+](https://img.shields.io/badge/Python-3.11%2B-3776AB?logo=python&logoColor=white)](https://www.python.org/)
[![Django 5.2](https://img.shields.io/badge/Django-5.2-092E20?logo=django&logoColor=white)](https://www.djangoproject.com/)
[![MySQL 8+](https://img.shields.io/badge/MySQL-8%2B-4479A1?logo=mysql&logoColor=white)](https://www.mysql.com/)
[![Pillow](https://img.shields.io/badge/Images-Pillow-6A9B47)](https://python-pillow.org/)
[![PyMuPDF](https://img.shields.io/badge/PDF-PyMuPDF-FF7138)](https://pymupdf.readthedocs.io/)

ConvertX provides browser-based tools for common PDF, image, document, data, audio, video, and archive tasks. Public conversion tools do not require user registration. Django Admin remains available for administrators.

> **Project status:** The application is an actively developed local project. Some conversions require external software such as FFmpeg or LibreOffice. See [External software](#external-software) and the feature notes below.

## Overview

- Django-powered public homepage, searchable tool directory, and tool-specific upload pages.
- 93 registered tools across seven categories.
- Image and PDF compression controls with actual output-size reporting.
- Private, temporary conversion storage; conversion requests do not create database jobs.
- MySQL remains configured for Django administration and related framework data, not for conversion files or conversion history.
- Responsive HTML, CSS, and JavaScript frontend.

## Features

### PDF

- PDF to JPG and PNG. Multi-page exports are packaged as ZIP files.
- PDF to TXT.
- PDF to DOCX using extracted text. Complex page layouts may not be retained.
- PDF to Excel using extracted page text in a spreadsheet; this is not full table reconstruction.
- PDF to PowerPoint using text-based slides; original page layout is not reproduced.
- PDF to HTML.
- Merge PDFs, split into one-page PDFs, rotate pages, and reverse page order.
- Add a text watermark, protect with a password, or unlock with the password.
- Remove selected pages or extract selected pages.
- Package rendered PDF pages as a ZIP.
- Compress PDF files.
- HTML to PDF (**requires LibreOffice**).
- Images to PDF, including multiple images in one PDF.

### Image

- Convert JPG to PNG or WEBP; PNG to JPG or WEBP; WEBP to JPG or PNG.
- Convert BMP to JPG or PNG; TIFF to JPG or PNG; HEIC/HEIF to JPG.
- Convert one or multiple images to PDF.
- Merge images, combine images horizontally, or combine images vertically.
- Resize, crop, rotate, and flip images.
- Manually compress an image toward a target size in MB, with optional width and height controls and JPG, PNG, or WEBP output.
- View image format, dimensions, and file size.
- Generate a QR-code PNG from an uploaded text file.

HEIC/HEIF conversion uses `pillow-heif`. Image transparency is retained by formats that support it; converting to JPEG removes transparency.

### Document

- DOC to DOCX, DOCX to DOC, DOC to PDF, and DOCX to PDF (**requires LibreOffice**).
- PDF to DOCX (text extraction; complex formatting may differ).
- DOCX to TXT and DOCX to HTML.
- XLSX to CSV and CSV to XLSX.
- XLSX to PDF and PPTX to PDF (**requires LibreOffice**).
- TXT to PDF and RTF to PDF (**requires LibreOffice**).

### Audio

- WAV, M4A, FLAC, and AAC to MP3; MP3 to WAV or AAC.
- Compress audio by selecting an MP3 bitrate.
- Trim audio by start and end time.
- Extract audio from video.

**All audio conversions require FFmpeg** installed and available on `PATH`.

### Video

- MP4 to AVI, WEBM, or MOV.
- MOV, AVI, MKV, and WEBM to MP4.
- Extract MP3 audio, or convert video to an animated GIF.
- Compress video with a CRF quality setting.
- Resize, trim, and capture a JPEG thumbnail.

**All video conversions require FFmpeg** installed and available on `PATH`.

### Data

- JSON to CSV and CSV to JSON.
- JSON to XML and XML to JSON.
- XML to CSV and CSV to XML.
- Spreadsheet CSV/XLSX conversions are listed under [Document](#document).

Malformed input data is rejected with a processing error. JSON-to-CSV expects a non-empty JSON array of objects.

### Archive

- Create ZIP archives from multiple uploaded files.
- Extract ZIP files into a downloadable ZIP.
- Create TAR and TAR.GZ archives; extract TAR and TAR.GZ into downloadable ZIP files.
- Extract 7Z archives using the Python `py7zr` package.
- Extract RAR archives using `rarfile` and an external UnRAR-compatible executable.
- Compress multiple files into ZIP.

Archive extraction applies path and size/entry-count checks. Do not treat archive validation as a substitute for malware scanning or isolated processing in a production deployment.

## Manual compression

### Image compression

The image compressor accepts JPG, JPEG, PNG, and WEBP uploads. Enter a target size in MB, choose an output format, and optionally constrain output width and height. The server adjusts compression settings and, if needed, dimensions. ConvertX reports the actual output size and whether it met the requested target; the target is not guaranteed for every image.

### PDF compression

The PDF compressor accepts a target size in MB, Low/Medium/High preset, image quality, DPI, and an optional rasterized fallback. The normal pass optimizes the PDF while retaining searchable text and vector elements where possible. If selected, the raster fallback can reduce size further but can make text non-searchable and reduce quality. The actual result size is reported, and a target is not claimed as achieved unless the output meets it.

## Technology stack

| Area | Technologies |
| --- | --- |
| Backend | Python 3.11+, Django 5.2 |
| Database | MySQL-compatible MySQL/TiDB Cloud, PyMySQL |
| Frontend | Django templates, HTML, CSS, JavaScript |
| Images | Pillow, `pillow-heif`, `qrcode` |
| PDF | PyMuPDF, pypdf |
| Office documents | python-docx, openpyxl, python-pptx |
| Data and archives | Python `csv`, `json`, `xml`, `zipfile`, `tarfile`; `py7zr`, `rarfile` |
| External converters | FFmpeg and LibreOffice (install separately for applicable tools) |

`requirements.txt` also includes `pdf2image` and pandas. Current PDF page rendering uses PyMuPDF, and the active CSV/XLSX code uses Python's CSV support and openpyxl.

## Project structure

```text
ConvertX/
├── config/
│   ├── settings.py
│   ├── urls.py
│   ├── asgi.py
│   └── wsgi.py
├── tools/
│   ├── management/commands/cleanup_files.py
│   ├── management/commands/check_converters.py
│   ├── migrations/
│   ├── admin.py
│   ├── models.py
│   ├── tests.py
│   ├── urls.py
│   ├── dependencies.py
│   └── views.py
├── templates/
│   ├── base.html
│   └── tools/
│       ├── home.html
│       ├── tool_list.html
│       └── tool_page.html
├── static/
│   ├── css/style.css
│   └── js/
│       ├── main.js
│       └── upload.js
├── .env.example
├── manage.py
└── requirements.txt
```

At runtime, private temporary conversion directories are created under the operating-system temporary directory by default. Set `TEMP_CONVERSION_ROOT` to use a different scratch path.

## Windows installation

### 1. Create and activate a virtual environment

Open PowerShell in the existing ConvertX folder:

```powershell
py -3.12 -m venv .venv
.\.venv\Scripts\Activate.ps1
python -m pip install --upgrade pip
pip install -r requirements.txt
```

Python 3.11 or newer is required. If PowerShell blocks activation, use the Python executable directly as `.\.venv\Scripts\python.exe`.

### 2. Configure environment variables

Create a local `.env` file:

```powershell
Copy-Item .env.example .env
```

Edit `.env` with your local MySQL credentials. A typical configuration includes:

```dotenv
SECRET_KEY=replace-with-a-long-random-secret
DEBUG=True
ALLOWED_HOSTS=127.0.0.1,localhost
DB_NAME=convertx_db
DB_USER=convertx_user
DB_PASSWORD=replace-with-your-local-password
DB_HOST=127.0.0.1
DB_PORT=3306
DB_SSL_VERIFY=False
DB_SSL_CA=
MAX_UPLOAD_MB=100
MAX_TOTAL_UPLOAD_MB=200
MAX_UPLOAD_FILES=20
TEMP_FILE_RETENTION_SECONDS=3600
MAX_IMAGE_PIXELS=40000000
MAX_ARCHIVE_ENTRIES=1000
MAX_ARCHIVE_UNPACKED_MB=256
MAX_OUTPUT_MB=512
FFMPEG_BINARY=
FFPROBE_BINARY=
LIBREOFFICE_BINARY=
UNRAR_BINARY=
```

Keep `.env` private and do not commit real passwords or Django secret keys.

### 3. Create the MySQL database and user

Run the following in a MySQL client, choosing a strong local password:

```sql
CREATE DATABASE convertx_db
  CHARACTER SET utf8mb4
  COLLATE utf8mb4_unicode_ci;

CREATE USER 'convertx_user'@'localhost'
  IDENTIFIED BY 'replace-with-your-local-password';

GRANT ALL PRIVILEGES ON convertx_db.*
  TO 'convertx_user'@'localhost';

FLUSH PRIVILEGES;
```

Use the same database name, user, and password in `.env`. Django migrations create the framework tables. Migration `tools.0002_delete_conversionjob` removes the legacy conversion-history table and its file paths; back up any history you need before migrating. Conversion requests do not store uploaded files or converted outputs in MySQL.

### TiDB Cloud production configuration

Set these values in the production platform's environment-variable settings; do not commit real credentials:

```dotenv
DB_NAME=<database-name>
DB_USER=<TiDB Cloud username from the Connect dialog>
DB_PASSWORD=<TiDB Cloud password>
DB_HOST=<TiDB Cloud endpoint>
DB_PORT=<port from the TiDB Cloud Connect dialog>
DB_SSL_VERIFY=True
DB_SSL_CA=<path-to-CA-PEM>
```

The Django MySQL backend remains unchanged. When `DB_HOST` contains `tidbcloud.com`, settings enable TLS certificate and hostname verification by default and refuse an explicit attempt to disable it. `DB_SSL_CA` is optional when the runtime's trusted CA store contains the issuer; for TiDB Cloud Dedicated, configure the CA certificate downloaded from the cluster's Connect dialog. For Starter/Essential, use the system trust store or provide the recommended root CA. The certificate file must be present at that path in the deployed runtime. TiDB Cloud usernames can be tier-specific; use the exact value shown in its Connect dialog. Ensure the TiDB Cloud network/IP access list permits the backend's egress.

Local Windows MySQL remains on `127.0.0.1:3306` with `DB_SSL_VERIFY=False` in `.env.example`. The database username and password are read only from environment variables.

### 4. Apply migrations and start the site

```powershell
python manage.py check
python manage.py check_converters
python manage.py migrate
python manage.py createsuperuser
python manage.py runserver
```

- Website: <http://127.0.0.1:8000/>
- Django Admin: <http://127.0.0.1:8000/admin/>

Public conversion tools do not require a user account. The superuser is for Django Admin.

## External software

### FFmpeg — audio and video tools

1. Install a Windows FFmpeg build from the [official FFmpeg download page](https://ffmpeg.org/download.html).
2. Add the directory containing `ffmpeg.exe` and `ffprobe.exe` to `PATH`, or set their executable paths in `.env`.
3. Open a new PowerShell window and verify:

   ```powershell
   ffmpeg -version
   ffprobe -version
   ```

For Windows systems with WinGet, the following package IDs were verified during local setup:

```powershell
winget install --id Gyan.FFmpeg --exact
winget install --id TheDocumentFoundation.LibreOffice --exact
winget install --id 7zip.7zip --exact
```

Gyan.FFmpeg is a third-party Windows build listed by FFmpeg's download page. Restart PowerShell or VS Code after an installer changes `PATH`. 7-Zip is used as an UnRAR-compatible reader for RAR extraction; it does not create RAR archives.

For Linux, install FFmpeg from your distribution or the official FFmpeg download page and ensure both executables are on the service `PATH`. ConvertX invokes them with an argument list (not a shell), applies a 600-second FFmpeg timeout, and uses FFprobe to validate output when FFprobe is available.

### LibreOffice — Office, RTF, and HTML-to-PDF conversions

1. Install [LibreOffice for Windows](https://www.libreoffice.org/download/download-libreoffice/).
2. Ensure `soffice.exe` (or `libreoffice.exe`) is available on `PATH`, or set `LIBREOFFICE_BINARY` to its full path. On a standard Windows installation, the program directory is commonly `C:\Program Files\LibreOffice\program`.
3. Open a new PowerShell window and verify that `soffice --version` runs.

For Linux, install LibreOffice from your distribution or the official download page and ensure `soffice` is available to the Django service account. Each conversion uses a private LibreOffice profile beneath that conversion's temporary directory and has a 300-second timeout.

### Archive and PDF dependency notes

- RAR extraction needs the Python `rarfile` dependency and an UnRAR-compatible executable. Set `UNRAR_BINARY` to an installed `unrar`, `unar`, `bsdtar`, `7z`, or `7zz` executable when it is not on `PATH`.
- 7Z extraction is handled through the Python `py7zr` dependency; a separate 7-Zip executable is not required by the current converter.
- The current PDF renderer uses PyMuPDF, so Poppler is not required for PDF-to-image operations.

### Executable configuration and status

The four executable settings are optional when their programs are on `PATH`:

| Variable | Executable | Used for |
| --- | --- | --- |
| `FFMPEG_BINARY` | `ffmpeg` | Audio and video conversion |
| `FFPROBE_BINARY` | `ffprobe` | Validation of FFmpeg output when available |
| `LIBREOFFICE_BINARY` | `soffice` or `libreoffice` | Office and HTML-to-PDF conversion |
| `UNRAR_BINARY` | `unrar`, `unar`, `bsdtar`, `7z`, or `7zz` | RAR extraction |

Use an absolute executable path when a service does not inherit the interactive user's `PATH`. On Windows, for example:

```dotenv
FFMPEG_BINARY='C:\ffmpeg\bin\ffmpeg.exe'
FFPROBE_BINARY='C:\ffmpeg\bin\ffprobe.exe'
LIBREOFFICE_BINARY='C:\Program Files\LibreOffice\program\soffice.exe'
UNRAR_BINARY='C:\Program Files\7-Zip\7z.exe'
```

Run `python manage.py check_converters` to see which optional executables the current environment can resolve. A missing executable disables only the tools that require it; it does not prevent Django from starting.

## Screenshots

Captured from the supplied live website:

![ConvertX homepage](ConvertX_Documentation/live-homepage.png)

![ConvertX PDF compression page](ConvertX_Documentation/live-compress-pdf.png)

## Workflow and architecture

```text
Browser
  │
  ├── GET / or /tools/                  Render homepage and tool directory
  ├── GET /tool/<slug>/                 Render the selected tool and settings
  └── POST /process/<slug>/             Upload file(s) and conversion settings
             │
             ├── Validate size, extension, claimed MIME type, and file content
             ├── Create a private, random temporary directory
             ├── Convert with Python libraries or an installed external program
             └── Stream the output in the same response; remove temporary files
                 when the response closes
```

The conversion runs in the Django request worker. Uploaded inputs, intermediates, and outputs stay in a private operating-system temporary directory. The output is streamed directly from the processing request, so a later request does not need to find a file on the same server instance. Conversion output and upload paths are not stored in MySQL.

## Privacy and temporary-file cleanup

- Every conversion uses a unique directory under the OS temporary directory by default. Set `TEMP_CONVERSION_ROOT` to override it.
- Temporary directories are private to the application account on POSIX systems and have unpredictable names.
- Failed conversions remove their temporary directory immediately.
- After a successful streamed response closes, its temporary directory is removed.
- Middleware checks for abandoned temporary files during web requests. The maximum retention is one hour.
- The cleanup command also expires files in the legacy app-owned `media/uploads`, `media/converted`, and `media/work` folders. It can be run manually:

  ```powershell
  python manage.py cleanup_files
  ```

  Schedule it at least every five minutes with Windows Task Scheduler or a production scheduler; request middleware cannot clean files while the site is completely idle.
- Migration `tools.0002_delete_conversionjob` removes the legacy conversion-history table, including its stored file paths. Back up or export any required history before applying it. The Django Admin site remains available for Django users, groups, and application administration, but it no longer records conversion jobs.

Avoid uploading confidential files to a public deployment unless its operational and privacy controls meet your requirements.

## Security considerations

- Configure `DEBUG=False`, a unique secret key, valid `ALLOWED_HOSTS`, HTTPS, and secure cookies before deployment.
- The application enforces per-file, combined-upload, and file-count limits. Current defaults are 100 MB per file, 200 MB total, 20 files, 40 million image pixels, 1,000 archive entries, 256 MB expanded archive data, and 512 MB output.
- Tool-specific extension and MIME checks are paired with format signatures or parsers for supported file types. Limits also apply to image pixels, output size, and archive expansion.
- Results are streamed as private, non-cacheable attachments. Media directories are not exposed through Django's debug media route.
- ZIP, TAR, 7Z, and RAR extraction validate member paths and apply entry/expanded-size limits. Continue to treat untrusted archives as hostile input.
- Run converters with OS-level resource limits and process isolation in production. Conversion timeouts and application-level validation do not replace sandboxing, malware scanning, rate limiting, storage quotas, or monitoring.
- HTML-to-PDF, LibreOffice, and FFmpeg process untrusted files; run these tools in isolated workers with restricted network egress and OS-level resource limits.

## Deployment and Vercel assessment

Django is supported by Vercel's Python runtime, but this repository has no Vercel-specific configuration and has not been deployed or integration-tested there. Vercel documentation says it can detect Django from `manage.py` and the WSGI/ASGI settings. Vercel's current Function request-body limit is 4.5 MB by default; a 20 MiB limit is in public beta and requires Fluid Compute, a 4 GB Performance function on Pro/Enterprise, and `VERCEL_SUPPORT_LARGE_REQUEST_BODY=1`. This is below ConvertX's 100 MB per-file default. Function execution, memory, and Python bundle limits also constrain media conversion: the documented defaults/maxima are 300 seconds on Hobby, up to 800 seconds on Pro/Enterprise (with an extended 1,800-second beta), 2 GB memory on Hobby and up to 4 GB on Pro/Enterprise, and 500 MB uncompressed for a standard Python bundle (large-function support up to 5 GB is beta).

The current request streams the result from the same function invocation and deletes scratch files when the response closes; it does not rely on a later Vercel invocation finding a local file. The browser currently materializes the response as a Blob to provide an in-page download link, so very large outputs can also use significant client memory. This does not remove Vercel's upload-body, CPU, memory, package-size, or external-binary limitations. In particular:

- Video/audio conversions need FFmpeg installed in the runtime; it is not installed by `requirements.txt`.
- DOC/DOCX/XLSX/PPTX/RTF/HTML-to-PDF operations need LibreOffice; it is not installed by `requirements.txt`.
- RAR extraction needs an UnRAR-compatible executable. 7Z, HEIC, and PDF/image processing also have native or resource-intensive dependencies.
- Dependency bundle size and all conversions have not been tested in a Vercel build. Large or long-running conversions should not be considered Vercel-supported.

For production, deploy Django on a container or VM service that supports the required upload size, conversion timeouts, memory/CPU, and private ephemeral scratch storage. Keep conversion processing and streamed download in one request where practical; isolate heavier external converters in restricted workers. Retain the existing MySQL configuration for Django administration only, not conversion history or file metadata, and schedule `cleanup_files` at least every five minutes. A static frontend may be hosted separately, but the conversion backend should not rely on durable/shared local filesystem behavior.

Official references: [Vercel Django deployment](https://vercel.com/docs/frameworks/full-stack/django), [Python runtime](https://vercel.com/docs/functions/runtimes/python), and [Function limits](https://vercel.com/docs/functions/limitations).

## Tests and checks

From the project directory, activate the virtual environment and run:

```powershell
.\.venv\Scripts\Activate.ps1
python -m pip check
python manage.py check
python manage.py check_converters
python manage.py test
```

`tools.tests.RegisteredToolSmokeTests` generates sample inputs and checks that all locally runnable outputs can be parsed or opened. When FFmpeg/FFprobe and LibreOffice are installed, integration smoke tests also exercise their media and document conversions. Those tests are skipped if their executables are unavailable. A real RAR archive is needed to verify RAR extraction; the project does not include one. A passing local suite is not a Vercel integration test.

## Troubleshooting

- **A converter is reported as missing:** Open a new terminal after changing `PATH`, run `python manage.py check_converters`, and set the matching absolute executable path in `.env` if the Django process still cannot resolve it.
- **FFmpeg conversion or output validation fails:** Verify both `ffmpeg -version` and `ffprobe -version`. Confirm the input is a supported file and that the configured executables are from the same FFmpeg installation.
- **LibreOffice conversion fails:** Verify `LIBREOFFICE_BINARY` points to `soffice.exe` (or `libreoffice` on Linux). Close stale LibreOffice processes and retry; ConvertX uses a separate temporary profile for each conversion.
- **RAR extraction cannot be verified:** Ensure `rarfile` is installed and `UNRAR_BINARY` points to `unrar`, `unar`, `bsdtar`, `7z`, or `7zz`. Test using a valid RAR fixture; 7-Zip cannot create RAR archives.
- **MySQL connection fails:** Confirm the MySQL service is running and check `DB_HOST`, `DB_PORT`, `DB_NAME`, and the local credentials in `.env`. Verify connectivity with a read-only `SELECT 1` before considering migrations.
- **A migration is pending:** Review its operations before applying it. In particular, `tools.0002_delete_conversionjob` removes the legacy conversion-history table and may delete its records.

## Future improvements

- Add OCR and better layout/table reconstruction for scanned PDFs and PDF-to-office conversions.
- Add progress reporting and background task processing for long-running conversions.
- Add integration tests for conversions that depend on FFmpeg and LibreOffice.
- Add deployment automation, observability, rate limiting, malware scanning, and stronger resource isolation.
- Add real screenshots and document the published deployment environment.

## Author and GitHub repository

- **Author:** Not specified.
- **GitHub repository:** [harijonnalagadda234-arch/convertx](https://github.com/harijonnalagadda234-arch/convertx)
