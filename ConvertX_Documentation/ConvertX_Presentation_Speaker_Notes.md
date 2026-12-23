# ConvertX Presentation Speaker Notes

Notes are supplied separately because python-pptx does not expose a supported speaker-notes authoring API.

## Slide 1: ConvertX

**Meaning:** File Conversion and Compression Platform

**How to present:** Project architecture • verified features • constraints

**Technical concepts:** Explain these slide terms in order: Project architecture • verified features • constraints. Relate each to the Django source and distinguish local evidence from external dependencies.

**Possible interviewer follow-up:** What is the key trade-off or limitation in convertx?

**Simple answer:** Project architecture • verified features • constraints The local code and tests support the implemented details; MySQL connectivity and Vercel backend behavior are not verified.

## Slide 2: Project Introduction

**Meaning:** One Django workspace for common file tasks.

**How to present:** 93 registered tools Seven categories Searchable, server-rendered interface

**Technical concepts:** Explain these slide terms in order: 93 registered tools; Seven categories; Searchable, server-rendered interface. Relate each to the Django source and distinguish local evidence from external dependencies.

**Possible interviewer follow-up:** What is the key trade-off or limitation in project introduction?

**Simple answer:** Searchable, server-rendered interface The local code and tests support the implemented details; MySQL connectivity and Vercel backend behavior are not verified.

## Slide 3: Abstract

**Meaning:** A catalog, upload workflow, and conversion dispatcher.

**How to present:** Python libraries and optional executables Temporary outputs streamed back to the browser Local checks passed; deployment is not confirmed

**Technical concepts:** Explain these slide terms in order: Python libraries and optional executables; Temporary outputs streamed back to the browser; Local checks passed; deployment is not confirmed. Relate each to the Django source and distinguish local evidence from external dependencies.

**Possible interviewer follow-up:** What is the key trade-off or limitation in abstract?

**Simple answer:** Local checks passed; deployment is not confirmed The local code and tests support the implemented details; MySQL connectivity and Vercel backend behavior are not verified.

## Slide 4: Problem Statement

**Meaning:** File tasks are scattered across different tools.

**How to present:** Format changes can lose fidelity Large files can consume resources External converters may be missing

**Technical concepts:** Explain these slide terms in order: Format changes can lose fidelity; Large files can consume resources; External converters may be missing. Relate each to the Django source and distinguish local evidence from external dependencies.

**Possible interviewer follow-up:** What is the key trade-off or limitation in problem statement?

**Simple answer:** External converters may be missing The local code and tests support the implemented details; MySQL connectivity and Vercel backend behavior are not verified.

## Slide 5: Project Objectives

**Meaning:** Make supported file tasks discoverable and testable.

**How to present:** Validate input before processing Keep outputs temporary Report unavailable dependencies clearly

**Technical concepts:** Explain these slide terms in order: Validate input before processing; Keep outputs temporary; Report unavailable dependencies clearly. Relate each to the Django source and distinguish local evidence from external dependencies.

**Possible interviewer follow-up:** What is the key trade-off or limitation in project objectives?

**Simple answer:** Report unavailable dependencies clearly The local code and tests support the implemented details; MySQL connectivity and Vercel backend behavior are not verified.

## Slide 6: Existing System

**Meaning:** Users often switch between unrelated file utilities.

**How to present:** Different interfaces and limits Hard to compare errors No single workflow

**Technical concepts:** Explain these slide terms in order: Different interfaces and limits; Hard to compare errors; No single workflow. Relate each to the Django source and distinguish local evidence from external dependencies.

**Possible interviewer follow-up:** What is the key trade-off or limitation in existing system?

**Simple answer:** No single workflow The local code and tests support the implemented details; MySQL connectivity and Vercel backend behavior are not verified.

## Slide 7: Proposed System

**Meaning:** A shared browser-to-Django conversion path.

**How to present:** Browse tool → upload → validate → convert → download Optional settings per tool Clean temporary files

**Technical concepts:** Explain these slide terms in order: Browse tool → upload → validate → convert → download; Optional settings per tool; Clean temporary files. Relate each to the Django source and distinguish local evidence from external dependencies.

**Possible interviewer follow-up:** What is the key trade-off or limitation in proposed system?

**Simple answer:** Clean temporary files The local code and tests support the implemented details; MySQL connectivity and Vercel backend behavior are not verified.

## Slide 8: Technology Stack

**Meaning:** Python + Django with HTML/CSS/JavaScript.

**How to present:** MySQL configured through environment variables Pillow, PyMuPDF, pypdf, python-docx, openpyxl FFmpeg / LibreOffice / RAR tools optional

**Technical concepts:** Explain these slide terms in order: MySQL configured through environment variables; Pillow, PyMuPDF, pypdf, python-docx, openpyxl; FFmpeg / LibreOffice / RAR tools optional. Relate each to the Django source and distinguish local evidence from external dependencies.

**Possible interviewer follow-up:** What is the key trade-off or limitation in technology stack?

**Simple answer:** FFmpeg / LibreOffice / RAR tools optional The local code and tests support the implemented details; MySQL connectivity and Vercel backend behavior are not verified.

## Slide 9: System Architecture

**Meaning:** Browser → Django → conversion engine → temporary storage.

**How to present:** URL dispatcher selects view tools.views validates and dispatches Streaming response returns the artifact

**Technical concepts:** Explain these slide terms in order: URL dispatcher selects view; tools.views validates and dispatches; Streaming response returns the artifact. Relate each to the Django source and distinguish local evidence from external dependencies.

**Possible interviewer follow-up:** What is the key trade-off or limitation in system architecture?

**Simple answer:** Streaming response returns the artifact The local code and tests support the implemented details; MySQL connectivity and Vercel backend behavior are not verified.

## Slide 10: Project Folder Structure

**Meaning:** One Django project and one tools app.

**How to present:** config/ settings, URLs, WSGI/ASGI tools/ views, URLs, tests, dependencies templates/ and static/ UI resources

**Technical concepts:** Explain these slide terms in order: config/ settings, URLs, WSGI/ASGI; tools/ views, URLs, tests, dependencies; templates/ and static/ UI resources. Relate each to the Django source and distinguish local evidence from external dependencies.

**Possible interviewer follow-up:** What is the key trade-off or limitation in project folder structure?

**Simple answer:** templates/ and static/ UI resources The local code and tests support the implemented details; MySQL connectivity and Vercel backend behavior are not verified.

## Slide 11: Frontend Architecture

**Meaning:** Django templates render pages; JavaScript handles upload UX.

**How to present:** Search / category browse FormData + fetch POST Blob download link and status messaging

**Technical concepts:** Explain these slide terms in order: Search / category browse; FormData + fetch POST; Blob download link and status messaging. Relate each to the Django source and distinguish local evidence from external dependencies.

**Possible interviewer follow-up:** What is the key trade-off or limitation in frontend architecture?

**Simple answer:** Blob download link and status messaging The local code and tests support the implemented details; MySQL connectivity and Vercel backend behavior are not verified.

## Slide 12: Backend Architecture

**Meaning:** One catalog and a shared conversion dispatcher.

**How to present:** POST /process/<slug>/ Input checks and temp directory _convert() routes the selected tool

**Technical concepts:** Explain these slide terms in order: POST /process/<slug>/; Input checks and temp directory; _convert() routes the selected tool. Relate each to the Django source and distinguish local evidence from external dependencies.

**Possible interviewer follow-up:** What is the key trade-off or limitation in backend architecture?

**Simple answer:** _convert() routes the selected tool The local code and tests support the implemented details; MySQL connectivity and Vercel backend behavior are not verified.

## Slide 13: Django MVT Architecture

**Meaning:** Model / View / Template responsibilities.

**How to present:** No current ConvertX model View owns request and conversion workflow Templates render catalog and forms

**Technical concepts:** Explain these slide terms in order: No current ConvertX model; View owns request and conversion workflow; Templates render catalog and forms. Relate each to the Django source and distinguish local evidence from external dependencies.

**Possible interviewer follow-up:** What is the key trade-off or limitation in django mvt architecture?

**Simple answer:** Templates render catalog and forms The local code and tests support the implemented details; MySQL connectivity and Vercel backend behavior are not verified.

## Slide 14: Database Architecture

**Meaning:** MySQL is configured, but conversions are not recorded.

**How to present:** PyMySQL is installed as MySQLdb driver Migrations create then delete old ConversionJob Database connectivity not tested

**Technical concepts:** Explain these slide terms in order: PyMySQL is installed as MySQLdb driver; Migrations create then delete old ConversionJob; Database connectivity not tested. Relate each to the Django source and distinguish local evidence from external dependencies.

**Possible interviewer follow-up:** What is the key trade-off or limitation in database architecture?

**Simple answer:** Database connectivity not tested The local code and tests support the implemented details; MySQL connectivity and Vercel backend behavior are not verified.

## Slide 15: PDF Conversion Tools

**Meaning:** 20 PDF catalog entries.

**How to present:** Render, extract, merge, split, rotate Watermark, protect, unlock, organize Compression target is best effort

**Technical concepts:** Explain these slide terms in order: Render, extract, merge, split, rotate; Watermark, protect, unlock, organize; Compression target is best effort. Relate each to the Django source and distinguish local evidence from external dependencies.

**Possible interviewer follow-up:** What is the key trade-off or limitation in pdf conversion tools?

**Simple answer:** Compression target is best effort The local code and tests support the implemented details; MySQL connectivity and Vercel backend behavior are not verified.

## Slide 16: Image Conversion Tools

**Meaning:** 23 image catalog entries.

**How to present:** JPG / PNG / WEBP / BMP / TIFF Resize, crop, rotate, flip, combine HEIC depends on optional support

**Technical concepts:** Explain these slide terms in order: JPG / PNG / WEBP / BMP / TIFF; Resize, crop, rotate, flip, combine; HEIC depends on optional support. Relate each to the Django source and distinguish local evidence from external dependencies.

**Possible interviewer follow-up:** What is the key trade-off or limitation in image conversion tools?

**Simple answer:** HEIC depends on optional support The local code and tests support the implemented details; MySQL connectivity and Vercel backend behavior are not verified.

## Slide 17: Document Conversion Tools

**Meaning:** 14 document entries.

**How to present:** DOCX / XLSX / CSV / JSON PDF export routes may require LibreOffice Complex formatting can differ

**Technical concepts:** Explain these slide terms in order: DOCX / XLSX / CSV / JSON; PDF export routes may require LibreOffice; Complex formatting can differ. Relate each to the Django source and distinguish local evidence from external dependencies.

**Possible interviewer follow-up:** What is the key trade-off or limitation in document conversion tools?

**Simple answer:** Complex formatting can differ The local code and tests support the implemented details; MySQL connectivity and Vercel backend behavior are not verified.

## Slide 18: Audio Processing

**Meaning:** 10 catalog entries; FFmpeg required.

**How to present:** Format conversion and bitrate compression Trimming and video audio extraction FFmpeg absent on this host

**Technical concepts:** Explain these slide terms in order: Format conversion and bitrate compression; Trimming and video audio extraction; FFmpeg absent on this host. Relate each to the Django source and distinguish local evidence from external dependencies.

**Possible interviewer follow-up:** What is the key trade-off or limitation in audio processing?

**Simple answer:** FFmpeg absent on this host The local code and tests support the implemented details; MySQL connectivity and Vercel backend behavior are not verified.

## Slide 19: Video Processing

**Meaning:** 13 catalog entries; FFmpeg required.

**How to present:** Format conversion, trim, resize, compress GIF and thumbnail operations End-to-end binaries not available locally

**Technical concepts:** Explain these slide terms in order: Format conversion, trim, resize, compress; GIF and thumbnail operations; End-to-end binaries not available locally. Relate each to the Django source and distinguish local evidence from external dependencies.

**Possible interviewer follow-up:** What is the key trade-off or limitation in video processing?

**Simple answer:** End-to-end binaries not available locally The local code and tests support the implemented details; MySQL connectivity and Vercel backend behavior are not verified.

## Slide 20: Archive and Data Conversion

**Meaning:** 9 archive + 4 data entries.

**How to present:** ZIP / TAR / TAR.GZ / 7Z / RAR JSON / XML / CSV conversions Path and expansion limits for archives

**Technical concepts:** Explain these slide terms in order: ZIP / TAR / TAR.GZ / 7Z / RAR; JSON / XML / CSV conversions; Path and expansion limits for archives. Relate each to the Django source and distinguish local evidence from external dependencies.

**Possible interviewer follow-up:** What is the key trade-off or limitation in archive and data conversion?

**Simple answer:** Path and expansion limits for archives The local code and tests support the implemented details; MySQL connectivity and Vercel backend behavior are not verified.

## Slide 21: Manual PDF Compression

**Meaning:** Optimize first; optional raster fallback.

**How to present:** PyMuPDF cleanup and deflate Quality / DPI settings Target size is not guaranteed

**Technical concepts:** Explain these slide terms in order: PyMuPDF cleanup and deflate; Quality / DPI settings; Target size is not guaranteed. Relate each to the Django source and distinguish local evidence from external dependencies.

**Possible interviewer follow-up:** What is the key trade-off or limitation in manual pdf compression?

**Simple answer:** Target size is not guaranteed The local code and tests support the implemented details; MySQL connectivity and Vercel backend behavior are not verified.

## Slide 22: Manual Image Compression

**Meaning:** Iteratively tune output quality and dimensions.

**How to present:** JPG / PNG / WEBP outputs Quality and scale adjusted toward target MB Visual quality may decrease

**Technical concepts:** Explain these slide terms in order: JPG / PNG / WEBP outputs; Quality and scale adjusted toward target MB; Visual quality may decrease. Relate each to the Django source and distinguish local evidence from external dependencies.

**Possible interviewer follow-up:** What is the key trade-off or limitation in manual image compression?

**Simple answer:** Visual quality may decrease The local code and tests support the implemented details; MySQL connectivity and Vercel backend behavior are not verified.

## Slide 23: File Upload Workflow

**Meaning:** Browser POSTs multipart FormData.

**How to present:** Count, size, extension, content validation Per-file 100 MB, total 200 MB defaults Unique private temporary directory

**Technical concepts:** Explain these slide terms in order: Count, size, extension, content validation; Per-file 100 MB, total 200 MB defaults; Unique private temporary directory. Relate each to the Django source and distinguish local evidence from external dependencies.

**Possible interviewer follow-up:** What is the key trade-off or limitation in file upload workflow?

**Simple answer:** Unique private temporary directory The local code and tests support the implemented details; MySQL connectivity and Vercel backend behavior are not verified.

## Slide 24: File Processing Workflow

**Meaning:** Validate → dispatch → check output.

**How to present:** Native Python libraries or configured executable Time limits for external processes Output nonempty and size cap checks

**Technical concepts:** Explain these slide terms in order: Native Python libraries or configured executable; Time limits for external processes; Output nonempty and size cap checks. Relate each to the Django source and distinguish local evidence from external dependencies.

**Possible interviewer follow-up:** What is the key trade-off or limitation in file processing workflow?

**Simple answer:** Output nonempty and size cap checks The local code and tests support the implemented details; MySQL connectivity and Vercel backend behavior are not verified.

## Slide 25: Download Workflow

**Meaning:** Stream as an attachment.

**How to present:** No-store and nosniff headers Browser creates a Blob URL Temporary response directory removed on close

**Technical concepts:** Explain these slide terms in order: No-store and nosniff headers; Browser creates a Blob URL; Temporary response directory removed on close. Relate each to the Django source and distinguish local evidence from external dependencies.

**Possible interviewer follow-up:** What is the key trade-off or limitation in download workflow?

**Simple answer:** Temporary response directory removed on close The local code and tests support the implemented details; MySQL connectivity and Vercel backend behavior are not verified.

## Slide 26: Temporary File Management

**Meaning:** Per-conversion temp folders plus expiry cleanup.

**How to present:** Default retention up to 1 hour Middleware cleanup on requests cleanup_files management command

**Technical concepts:** Explain these slide terms in order: Default retention up to 1 hour; Middleware cleanup on requests; cleanup_files management command. Relate each to the Django source and distinguish local evidence from external dependencies.

**Possible interviewer follow-up:** What is the key trade-off or limitation in temporary file management?

**Simple answer:** cleanup_files management command The local code and tests support the implemented details; MySQL connectivity and Vercel backend behavior are not verified.

## Slide 27: Security Implementation

**Meaning:** Layered checks reduce common file risks.

**How to present:** CSRF + POST-only processing Archive traversal and expansion checks Signed download tokens and sanitized errors

**Technical concepts:** Explain these slide terms in order: CSRF + POST-only processing; Archive traversal and expansion checks; Signed download tokens and sanitized errors. Relate each to the Django source and distinguish local evidence from external dependencies.

**Possible interviewer follow-up:** What is the key trade-off or limitation in security implementation?

**Simple answer:** Signed download tokens and sanitized errors The local code and tests support the implemented details; MySQL connectivity and Vercel backend behavior are not verified.

## Slide 28: Actual Website Screenshots

**Meaning:** Captured live UI, not backend test evidence.

**How to present:** Homepage visual PDF compression controls Deployment conversion path remains unverified

**Technical concepts:** Explain these slide terms in order: Homepage visual; PDF compression controls; Deployment conversion path remains unverified. Relate each to the Django source and distinguish local evidence from external dependencies.

**Possible interviewer follow-up:** What is the key trade-off or limitation in actual website screenshots?

**Simple answer:** Deployment conversion path remains unverified The local code and tests support the implemented details; MySQL connectivity and Vercel backend behavior are not verified.

## Slide 29: GitHub Repository

**Meaning:** Source of truth for the inspected Django project.

**How to present:** harijonnalagadda234-arch/convertx 93 routes in tools/views.py No deployment-specific config found

**Technical concepts:** Explain these slide terms in order: harijonnalagadda234-arch/convertx; 93 routes in tools/views.py; No deployment-specific config found. Relate each to the Django source and distinguish local evidence from external dependencies.

**Possible interviewer follow-up:** What is the key trade-off or limitation in github repository?

**Simple answer:** No deployment-specific config found The local code and tests support the implemented details; MySQL connectivity and Vercel backend behavior are not verified.

## Slide 30: Vercel Deployment

**Meaning:** The supplied public website responds.

**How to present:** Homepage and tool page load No Vercel config in repository Backend processing/database not verified

**Technical concepts:** Explain these slide terms in order: Homepage and tool page load; No Vercel config in repository; Backend processing/database not verified. Relate each to the Django source and distinguish local evidence from external dependencies.

**Possible interviewer follow-up:** What is the key trade-off or limitation in vercel deployment?

**Simple answer:** Backend processing/database not verified The local code and tests support the implemented details; MySQL connectivity and Vercel backend behavior are not verified.

## Slide 31: Testing and Results

**Meaning:** 21 tests passed; Django system check clean.

**How to present:** 60 locally runnable routes produced nonempty output 23 FFmpeg, 9 LibreOffice, 1 RAR paths not success-tested No DB or Vercel integration test

**Technical concepts:** Explain these slide terms in order: 60 locally runnable routes produced nonempty output; 23 FFmpeg, 9 LibreOffice, 1 RAR paths not success-tested; No DB or Vercel integration test. Relate each to the Django source and distinguish local evidence from external dependencies.

**Possible interviewer follow-up:** What is the key trade-off or limitation in testing and results?

**Simple answer:** No DB or Vercel integration test The local code and tests support the implemented details; MySQL connectivity and Vercel backend behavior are not verified.

## Slide 32: Challenges and Next Steps

**Meaning:** Fix verified defects; measure production constraints.

**How to present:** PDF-to-ZIP now uses Pixmap.tobytes('png') Consider worker queue and shared object storage Add deployment integration and load tests

**Technical concepts:** Explain these slide terms in order: PDF-to-ZIP now uses Pixmap.tobytes('png'); Consider worker queue and shared object storage; Add deployment integration and load tests. Relate each to the Django source and distinguish local evidence from external dependencies.

**Possible interviewer follow-up:** What is the key trade-off or limitation in challenges and next steps?

**Simple answer:** Add deployment integration and load tests The local code and tests support the implemented details; MySQL connectivity and Vercel backend behavior are not verified.

## Slide 33: Interview Preparation

**Meaning:** Explain evidence, trade-offs, and unknowns.

**How to present:** Walk through upload → validation → conversion → download Discuss MVT, temp cleanup, dependencies, security Say clearly what has not been verified

**Technical concepts:** Explain these slide terms in order: Walk through upload → validation → conversion → download; Discuss MVT, temp cleanup, dependencies, security; Say clearly what has not been verified. Relate each to the Django source and distinguish local evidence from external dependencies.

**Possible interviewer follow-up:** What is the key trade-off or limitation in interview preparation?

**Simple answer:** Say clearly what has not been verified The local code and tests support the implemented details; MySQL connectivity and Vercel backend behavior are not verified.

## Slide 34: Thank You

**Meaning:** Questions?

**How to present:** ConvertX • File Conversion and Compression Platform

**Technical concepts:** Explain these slide terms in order: ConvertX • File Conversion and Compression Platform. Relate each to the Django source and distinguish local evidence from external dependencies.

**Possible interviewer follow-up:** What is the key trade-off or limitation in thank you?

**Simple answer:** ConvertX • File Conversion and Compression Platform The local code and tests support the implemented details; MySQL connectivity and Vercel backend behavior are not verified.
