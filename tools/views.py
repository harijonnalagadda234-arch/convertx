import csv
import io
import json
import os
import shutil
import subprocess
import zipfile
import tarfile
import xml.etree.ElementTree as ET
import re
import time
import uuid
from pathlib import Path

import pymupdf
from PIL import Image, ImageOps
from django.conf import settings
from django.core import signing
from django.http import FileResponse, JsonResponse, Http404
from django.shortcuts import render
from django.utils.text import get_valid_filename
from django.views.decorators.http import require_POST
from pypdf import PdfReader, PdfWriter
from docx import Document
from openpyxl import Workbook
from pptx import Presentation

try:
    import pillow_heif
    pillow_heif.register_heif_opener()
except ImportError:
    pillow_heif = None

TOOLS = [
    {"slug":"pdf-to-jpg","name":"PDF to JPG","category":"PDF","description":"Convert PDF pages into JPG images.","accept":".pdf","icon":"file-image"},
    {"slug":"pdf-to-png","name":"PDF to PNG","category":"PDF","description":"Export PDF pages as PNG images.","accept":".pdf","icon":"file-image"},
    {"slug":"pdf-to-docx","name":"PDF to DOCX","category":"PDF","description":"Extract PDF text into a DOCX document. Complex layouts may differ.","accept":".pdf","icon":"file-text"},
    {"slug":"pdf-to-text","name":"PDF to Text","category":"PDF","description":"Extract searchable text from a PDF.","accept":".pdf","icon":"file-text"},
    {"slug":"pdf-to-excel","name":"PDF to Excel","category":"PDF","description":"Extract PDF text and tables into an XLSX spreadsheet.","accept":".pdf","icon":"table"},
    {"slug":"pdf-to-powerpoint","name":"PDF to PowerPoint","category":"PDF","description":"Create slides from PDF pages.","accept":".pdf","icon":"presentation"},
    {"slug":"pdf-to-html","name":"PDF to HTML","category":"PDF","description":"Create a searchable HTML version of a PDF.","accept":".pdf","icon":"code"},
    {"slug":"merge-pdf","name":"Merge PDF","category":"PDF","description":"Combine multiple PDF files into one.","accept":".pdf","multiple":True,"icon":"files"},
    {"slug":"split-pdf","name":"Split PDF","category":"PDF","description":"Split a PDF into one-page PDF files in a ZIP archive.","accept":".pdf","icon":"scissors"},
    {"slug":"compress-pdf","name":"Compress PDF","category":"PDF","description":"Reduce PDF size by optimizing embedded images. Quality loss may occur.","accept":".pdf","icon":"file-down"},
    {"slug":"rotate-pdf","name":"Rotate PDF","category":"PDF","description":"Rotate PDF pages.","accept":".pdf","icon":"rotate-cw"},
    {"slug":"watermark-pdf","name":"PDF Watermark","category":"PDF","description":"Add text to every PDF page.","accept":".pdf","icon":"badge"},
    {"slug":"protect-pdf","name":"Protect PDF","category":"PDF","description":"Encrypt a PDF with a password.","accept":".pdf","icon":"lock"},
    {"slug":"unlock-pdf","name":"Unlock PDF","category":"PDF","description":"Remove PDF password protection.","accept":".pdf","icon":"unlock"},
    {"slug":"organize-pdf","name":"Organize PDF","category":"PDF","description":"Reverse PDF pages for basic organization.","accept":".pdf","icon":"list"},
    {"slug":"remove-pdf-pages","name":"Remove PDF Pages","category":"PDF","description":"Remove selected pages from a PDF.","accept":".pdf","icon":"trash"},
    {"slug":"extract-pdf-pages","name":"Extract PDF Pages","category":"PDF","description":"Extract selected pages into a PDF.","accept":".pdf","icon":"copy"},
    {"slug":"pdf-to-zip","name":"PDF to ZIP","category":"PDF","description":"Package PDF and extracted page images in a ZIP.","accept":".pdf","icon":"archive"},
    {"slug":"html-to-pdf","name":"HTML to PDF","category":"PDF","description":"Convert an HTML file to PDF.","accept":".html,.htm","icon":"code"},
    {"slug":"images-to-pdf","name":"Images to PDF","category":"PDF","description":"Combine multiple images into one PDF.","accept":".jpg,.jpeg,.png,.webp,.bmp,.tif,.tiff","multiple":True,"icon":"file-image"},

    {"slug":"jpg-to-png","name":"JPG to PNG","category":"Image","description":"Convert JPG images to PNG.","accept":".jpg,.jpeg","icon":"image"},
    {"slug":"png-to-webp","name":"PNG to WEBP","category":"Image","description":"Convert PNG images to WEBP.","accept":".png","icon":"image"},
    {"slug":"png-to-jpg","name":"PNG to JPG","category":"Image","description":"Convert PNG images to JPG.","accept":".png","icon":"image"},
    {"slug":"webp-to-jpg","name":"WEBP to JPG","category":"Image","description":"Convert WEBP images to JPG.","accept":".webp","icon":"image"},
    {"slug":"webp-to-png","name":"WEBP to PNG","category":"Image","description":"Convert WEBP images to PNG.","accept":".webp","icon":"image"},
    {"slug":"jpg-to-webp","name":"JPG to WEBP","category":"Image","description":"Convert JPG images to WEBP.","accept":".jpg,.jpeg","icon":"image"},
    {"slug":"bmp-to-jpg","name":"BMP to JPG","category":"Image","description":"Convert BMP images to JPG.","accept":".bmp","icon":"image"},
    {"slug":"bmp-to-png","name":"BMP to PNG","category":"Image","description":"Convert BMP images to PNG.","accept":".bmp","icon":"image"},
    {"slug":"tiff-to-jpg","name":"TIFF to JPG","category":"Image","description":"Convert TIFF images to JPG.","accept":".tif,.tiff","icon":"image"},
    {"slug":"tiff-to-png","name":"TIFF to PNG","category":"Image","description":"Convert TIFF images to PNG.","accept":".tif,.tiff","icon":"image"},
    {"slug":"heic-to-jpg","name":"HEIC to JPG","category":"Image","description":"Convert HEIC images to JPG.","accept":".heic,.heif","icon":"image"},
    {"slug":"image-to-pdf","name":"Image to PDF","category":"Image","description":"Convert an image to PDF.","accept":".jpg,.jpeg,.png,.webp,.bmp,.tif,.tiff","icon":"file-image"},
    {"slug":"multiple-images-to-pdf","name":"Multiple Images to PDF","category":"Image","description":"Create a PDF from multiple images.","accept":".jpg,.jpeg,.png,.webp,.bmp,.tif,.tiff","multiple":True,"icon":"files"},
    {"slug":"merge-images","name":"Merge Images","category":"Image","description":"Merge uploaded images into one image.","accept":".jpg,.jpeg,.png,.webp,.bmp","multiple":True,"icon":"images"},
    {"slug":"combine-images-horizontal","name":"Combine Images Horizontally","category":"Image","description":"Place images side by side.","accept":".jpg,.jpeg,.png,.webp,.bmp","multiple":True,"icon":"columns"},
    {"slug":"combine-images-vertical","name":"Combine Images Vertically","category":"Image","description":"Stack images vertically.","accept":".jpg,.jpeg,.png,.webp,.bmp","multiple":True,"icon":"rows"},
    {"slug":"resize-image","name":"Resize Image","category":"Image","description":"Resize an image with width and height controls.","accept":".jpg,.jpeg,.png,.webp,.bmp,.tif,.tiff","icon":"maximize-2"},
    {"slug":"crop-image","name":"Crop Image","category":"Image","description":"Crop an image to entered dimensions.","accept":".jpg,.jpeg,.png,.webp,.bmp,.tif,.tiff","icon":"crop"},
    {"slug":"rotate-image","name":"Rotate Image","category":"Image","description":"Rotate an image by a selected angle.","accept":".jpg,.jpeg,.png,.webp,.bmp,.tif,.tiff","icon":"rotate-cw"},
    {"slug":"flip-image","name":"Flip Image","category":"Image","description":"Flip an image horizontally or vertically.","accept":".jpg,.jpeg,.png,.webp,.bmp,.tif,.tiff","icon":"flip"},
    {"slug":"compress-image","name":"Compress Image","category":"Image","description":"Manually compress an image toward a target MB size.","accept":".jpg,.jpeg,.png,.webp","icon":"minimize-2"},
    {"slug":"image-metadata","name":"Image Metadata Viewer","category":"Image","description":"View image dimensions and metadata.","accept":".jpg,.jpeg,.png,.webp,.bmp,.tif,.tiff,.heic,.heif","icon":"info"},
    {"slug":"qr-to-png","name":"QR Code to PNG","category":"Image","description":"Generate a QR code PNG from text.","accept":".txt","icon":"qr-code"},

    {"slug":"docx-to-pdf","name":"Word to PDF","category":"Document","description":"Convert DOCX documents to PDF using LibreOffice.","accept":".docx","icon":"file-text"},
    {"slug":"doc-to-docx","name":"DOC to DOCX","category":"Document","description":"Convert DOC to DOCX using LibreOffice.","accept":".doc","icon":"file-text"},
    {"slug":"docx-to-doc","name":"DOCX to DOC","category":"Document","description":"Convert DOCX to DOC using LibreOffice.","accept":".docx","icon":"file-text"},
    {"slug":"doc-to-pdf","name":"DOC to PDF","category":"Document","description":"Convert DOC to PDF using LibreOffice.","accept":".doc","icon":"file-text"},
    {"slug":"docx-to-text","name":"DOCX to TXT","category":"Document","description":"Extract text from a DOCX document.","accept":".docx","icon":"file-text"},
    {"slug":"docx-to-html","name":"DOCX to HTML","category":"Document","description":"Convert DOCX content to HTML.","accept":".docx","icon":"code"},
    {"slug":"xlsx-to-csv","name":"XLSX to CSV","category":"Document","description":"Convert the first XLSX sheet to CSV.","accept":".xlsx","icon":"table"},
    {"slug":"csv-to-xlsx","name":"CSV to XLSX","category":"Document","description":"Convert CSV data to XLSX.","accept":".csv","icon":"table"},
    {"slug":"xlsx-to-pdf","name":"XLSX to PDF","category":"Document","description":"Convert XLSX spreadsheets to PDF.","accept":".xlsx","icon":"file-text"},
    {"slug":"pptx-to-pdf","name":"PPTX to PDF","category":"Document","description":"Convert PPTX presentations to PDF.","accept":".pptx","icon":"presentation"},
    {"slug":"txt-to-pdf","name":"TXT to PDF","category":"Document","description":"Convert plain text to PDF.","accept":".txt","icon":"file-text"},
    {"slug":"rtf-to-pdf","name":"RTF to PDF","category":"Document","description":"Convert RTF documents to PDF.","accept":".rtf","icon":"file-text"},

    {"slug":"csv-to-json","name":"CSV to JSON","category":"Document","description":"Convert CSV data to JSON.","accept":".csv","icon":"braces"},
    {"slug":"json-to-csv","name":"JSON to CSV","category":"Document","description":"Convert a JSON array of objects to CSV.","accept":".json","icon":"table"},
    {"slug":"json-to-xml","name":"JSON to XML","category":"Data","description":"Convert JSON objects to XML.","accept":".json","icon":"code"},
    {"slug":"xml-to-json","name":"XML to JSON","category":"Data","description":"Convert XML to JSON.","accept":".xml","icon":"braces"},
    {"slug":"xml-to-csv","name":"XML to CSV","category":"Data","description":"Convert XML elements to CSV.","accept":".xml","icon":"table"},
    {"slug":"csv-to-xml","name":"CSV to XML","category":"Data","description":"Convert CSV rows to XML.","accept":".csv","icon":"code"},

    {"slug":"mp4-to-avi","name":"MP4 to AVI","category":"Video","description":"Convert MP4 video to AVI.","accept":".mp4","icon":"video"},
    {"slug":"mp4-to-webm","name":"MP4 to WEBM","category":"Video","description":"Convert MP4 video to WEBM.","accept":".mp4","icon":"video"},
    {"slug":"mp4-to-mov","name":"MP4 to MOV","category":"Video","description":"Convert MP4 video to MOV.","accept":".mp4","icon":"video"},
    {"slug":"mov-to-mp4","name":"MOV to MP4","category":"Video","description":"Convert MOV video to MP4.","accept":".mov","icon":"video"},
    {"slug":"avi-to-mp4","name":"AVI to MP4","category":"Video","description":"Convert AVI video to MP4.","accept":".avi","icon":"video"},
    {"slug":"mkv-to-mp4","name":"MKV to MP4","category":"Video","description":"Convert MKV video to MP4.","accept":".mkv","icon":"video"},
    {"slug":"webm-to-mp4","name":"WEBM to MP4","category":"Video","description":"Convert WEBM video to MP4.","accept":".webm","icon":"video"},
    {"slug":"video-to-mp3","name":"Video to MP3","category":"Video","description":"Extract audio from a video using FFmpeg.","accept":".mp4,.mov,.mkv,.webm","icon":"audio-lines"},
    {"slug":"video-to-gif","name":"Video to GIF","category":"Video","description":"Create an animated GIF from a video.","accept":".mp4,.mov,.mkv,.webm,.avi","icon":"film"},
    {"slug":"compress-video","name":"Compress Video","category":"Video","description":"Re-encode a video at a smaller bitrate using FFmpeg.","accept":".mp4,.mov,.mkv,.webm","icon":"video"},
    {"slug":"resize-video","name":"Resize Video","category":"Video","description":"Resize video resolution using FFmpeg.","accept":".mp4,.mov,.mkv,.webm,.avi","icon":"maximize-2"},
    {"slug":"trim-video","name":"Trim Video","category":"Video","description":"Trim a video by start and end time.","accept":".mp4,.mov,.mkv,.webm,.avi","icon":"scissors"},
    {"slug":"video-thumbnail","name":"Video Thumbnail","category":"Video","description":"Capture a JPEG thumbnail from a video.","accept":".mp4,.mov,.mkv,.webm,.avi","icon":"image"},

    {"slug":"wav-to-mp3","name":"WAV to MP3","category":"Audio","description":"Convert WAV audio to MP3.","accept":".wav","icon":"music"},
    {"slug":"mp3-to-wav","name":"MP3 to WAV","category":"Audio","description":"Convert MP3 audio to WAV.","accept":".mp3","icon":"music"},
    {"slug":"m4a-to-mp3","name":"M4A to MP3","category":"Audio","description":"Convert M4A audio to MP3.","accept":".m4a","icon":"music"},
    {"slug":"flac-to-mp3","name":"FLAC to MP3","category":"Audio","description":"Convert FLAC audio to MP3.","accept":".flac","icon":"music"},
    {"slug":"aac-to-mp3","name":"AAC to MP3","category":"Audio","description":"Convert AAC audio to MP3.","accept":".aac","icon":"music"},
    {"slug":"mp3-to-aac","name":"MP3 to AAC","category":"Audio","description":"Convert MP3 audio to AAC.","accept":".mp3","icon":"music"},
    {"slug":"compress-audio","name":"Audio Compress","category":"Audio","description":"Compress audio bitrate with FFmpeg.","accept":".mp3,.wav,.m4a,.aac,.flac,.ogg","icon":"minimize-2"},
    {"slug":"trim-audio","name":"Audio Trim","category":"Audio","description":"Trim audio by start and end time.","accept":".mp3,.wav,.m4a,.aac,.flac,.ogg","icon":"scissors"},
    {"slug":"video-to-audio","name":"Video to Audio","category":"Audio","description":"Extract audio from a video.","accept":".mp4,.mov,.mkv,.webm,.avi","icon":"audio-lines"},
    {"slug":"audio-to-mp3","name":"Audio to MP3","category":"Audio","description":"Convert audio to MP3 using FFmpeg.","accept":".wav,.aac,.flac,.m4a,.ogg","icon":"music"},

    {"slug":"create-zip","name":"Create ZIP","category":"Archive","description":"Create a ZIP archive from uploaded files.","accept":"*","multiple":True,"icon":"archive"},
    {"slug":"extract-zip","name":"Extract ZIP","category":"Archive","description":"Extract a ZIP archive into a downloadable ZIP of its contents.","accept":".zip","icon":"folder-open"},
    {"slug":"create-tar","name":"Create TAR","category":"Archive","description":"Create a TAR archive from uploaded files.","accept":"*","multiple":True,"icon":"archive"},
    {"slug":"extract-tar","name":"Extract TAR","category":"Archive","description":"Securely extract and repackage a TAR archive.","accept":".tar","icon":"folder-open"},
    {"slug":"create-targz","name":"Create TAR.GZ","category":"Archive","description":"Create a compressed TAR.GZ archive.","accept":"*","multiple":True,"icon":"archive"},
    {"slug":"extract-targz","name":"Extract TAR.GZ","category":"Archive","description":"Securely extract a TAR.GZ archive.","accept":".tgz,.tar.gz","icon":"folder-open"},
    {"slug":"extract-7z","name":"Extract 7Z","category":"Archive","description":"Extract a 7Z archive when py7zr is available.","accept":".7z","icon":"folder-open"},
    {"slug":"extract-rar","name":"Extract RAR","category":"Archive","description":"Extract RAR when supported by the server.","accept":".rar","icon":"folder-open"},
    {"slug":"compress-files","name":"Compress Multiple Files","category":"Archive","description":"Package multiple files into ZIP.","accept":"*","multiple":True,"icon":"archive"},
]

def home(request):
    query = request.GET.get("q","").strip().lower()
    items = [t for t in TOOLS if not query or query in (t["name"]+" "+t["category"]+" "+t["description"]).lower()]
    categories = sorted(set(t["category"] for t in TOOLS))
    category_cards = [{"name":name,"count":sum(t["category"] == name for t in TOOLS)} for name in categories]
    return render(request, "tools/home.html", {"tools": TOOLS[:9], "recent_tools": TOOLS[-6:], "search_results": items if query else [], "query":query, "categories":categories,"category_cards":category_cards})

def tool_list(request):
    category = request.GET.get("category", "")
    query = request.GET.get("q","").strip().lower()
    items = [t for t in TOOLS if (not category or t["category"] == category) and (not query or query in (t["name"]+" "+t["category"]+" "+t["description"]).lower())]
    return render(request, "tools/tool_list.html", {"tools": items, "categories": sorted(set(t["category"] for t in TOOLS)), "active_category": category, "query":query})

def tool_page(request, slug):
    tool = next((t for t in TOOLS if t["slug"] == slug), None)
    if not tool:
        raise Http404("Tool not found")
    return render(request, "tools/tool_page.html", {"tool": tool})

def _safe_name(name):
    return get_valid_filename(Path(name).name)[:180] or "uploaded_file"

def _temp_root():
    return Path(settings.TEMP_CONVERSION_ROOT)

def _retention_seconds():
    return min(3600, max(1, int(settings.TEMP_FILE_RETENTION_SECONDS)))

def cleanup_expired_temp_dirs(now=None):
    root = _temp_root()
    if not root.exists():
        return 0
    current_time = now if now is not None else time.time()
    cutoff = current_time - _retention_seconds()
    removed = 0
    for child in root.iterdir():
        if not re.fullmatch(r"[0-9a-f]{32}", child.name):
            continue
        try:
            if child.is_symlink() or not child.is_dir():
                if child.is_symlink() and child.stat().st_mtime < cutoff:
                    child.unlink()
                    removed += 1
                continue
            marker = child / ".created"
            processing = child / ".processing"
            timestamp_file = processing if processing.exists() else marker
            created = timestamp_file.stat().st_mtime if timestamp_file.exists() else child.stat().st_mtime
            if created < cutoff:
                shutil.rmtree(child)
                removed += 1
        except FileNotFoundError:
            continue
    return removed

def _new_temp_dir():
    root = _temp_root()
    root.mkdir(parents=True, exist_ok=True)
    directory = root / uuid.uuid4().hex
    directory.mkdir()
    (directory / ".created").touch()
    (directory / ".processing").touch()
    return directory

def _remove_temp_dir(directory):
    if directory is not None:
        shutil.rmtree(directory, ignore_errors=True)

def _conversion_error_message(exc):
    generic = "The file could not be processed. Check its format and settings, then try again."
    message = str(exc)
    if not isinstance(exc, RuntimeError):
        return generic
    if re.search(r"(?:[A-Za-z]:[\\/]|(?:^|\s)/(?:[^\s/]+/)+)", message):
        return generic
    return message

class TemporaryFileResponse(FileResponse):
    def __init__(self, *args, temp_directory, **kwargs):
        self.temp_directory = temp_directory
        super().__init__(*args, **kwargs)

    def close(self):
        try:
            super().close()
        finally:
            _remove_temp_dir(self.temp_directory)

def _run_ffmpeg(args):
    if not shutil.which("ffmpeg"):
        raise RuntimeError("FFmpeg is not installed or not available on PATH.")
    result = subprocess.run(["ffmpeg", "-y", *args], capture_output=True, text=True, timeout=600)
    if result.returncode:
        raise RuntimeError("FFmpeg could not process this file. Check the format and try again.")

def _open_image(path):
    im = Image.open(path)
    try:
        im = ImageOps.exif_transpose(im)
    except Exception:
        pass
    return im

def _libreoffice_convert(source, output_dir, output_format):
    soffice = shutil.which("soffice") or shutil.which("libreoffice")
    if not soffice:
        raise RuntimeError("LibreOffice is required. Install it and add soffice or libreoffice to PATH.")
    result = subprocess.run([soffice, "--headless", "--convert-to", output_format, "--outdir", str(output_dir), str(source.path)], capture_output=True, text=True, timeout=300)
    if result.returncode:
        raise RuntimeError("LibreOffice could not complete the conversion.")
    candidates = list(output_dir.glob("*." + output_format))
    if not candidates:
        raise RuntimeError("LibreOffice did not produce an output file.")
    return candidates[-1]

def _manual_image(source, output_dir, request):
    im = _open_image(source.path).copy()
    width = int(request.POST.get("width") or 0)
    height = int(request.POST.get("height") or 0)
    if width or height:
        im.thumbnail((width or im.width, height or im.height), Image.Resampling.LANCZOS)
    target_mb = float(request.POST.get("target_mb") or 0)
    target_bytes = target_mb * 1024 * 1024
    fmt_name = (request.POST.get("output_format") or "JPG").upper()
    fmt = {"JPG":"JPEG","JPEG":"JPEG","PNG":"PNG","WEBP":"WEBP"}.get(fmt_name, "JPEG")
    suffix = {"JPEG":".jpg","PNG":".png","WEBP":".webp"}[fmt]
    output = output_dir / ("compressed" + suffix)
    quality = 90
    scale = 1.0
    for _ in range(14):
        trial = im.copy()
        if scale < 1.0:
            trial = trial.resize((max(1, int(trial.width * scale)), max(1, int(trial.height * scale))), Image.Resampling.LANCZOS)
        save_im = trial.convert("RGB") if fmt == "JPEG" else trial
        save_im.save(output, format=fmt, quality=quality, optimize=True)
        size = output.stat().st_size
        if not target_bytes or size <= target_bytes:
            break
        if quality > 35:
            quality -= 8
        elif scale > 0.35:
            scale -= 0.12
        else:
            break
    return output

def _manual_pdf(source, output_dir, request):
    target_mb = float(request.POST.get("target_mb") or 0)
    target_bytes = target_mb * 1024 * 1024
    level = (request.POST.get("compression") or "medium").lower()
    image_quality = int(request.POST.get("image_quality") or {"low":85,"medium":65,"high":45}.get(level,65))
    dpi = int(request.POST.get("dpi") or {"low":150,"medium":120,"high":96}.get(level,120))
    doc = pymupdf.open(source.path)
    output = output_dir / "compressed.pdf"
    doc.save(output, garbage=4, deflate=True, clean=True)
    doc.close()
    if target_bytes and output.stat().st_size > target_bytes and request.POST.get("raster_fallback") == "on":
        src = pymupdf.open(source.path)
        raster = pymupdf.open()
        for page in src:
            pix = page.get_pixmap(matrix=pymupdf.Matrix(dpi/72, dpi/72), alpha=False)
            img = output_dir / ("raster-%04d.jpg" % page.number)
            pix.save(img, jpg_quality=image_quality)
            rp = raster.new_page(width=page.rect.width, height=page.rect.height)
            rp.insert_image(rp.rect, filename=str(img))
        raster.save(output, garbage=4, deflate=True)
        raster.close()
        src.close()
    return output

def _convert(slug, uploaded_paths, output_dir, request):
    source = uploaded_paths[0]
    ext = Path(source.name).suffix.lower()

    if slug in ("pdf-to-jpg", "pdf-to-png"):
        doc = pymupdf.open(source.path)
        images = []
        for i, page in enumerate(doc):
            pix = page.get_pixmap(matrix=pymupdf.Matrix(1.5,1.5), alpha=False)
            p = output_dir / ("page-%d.%s" % (i+1, "jpg" if slug.endswith("jpg") else "png"))
            pix.save(p)
            images.append(p)
        doc.close()
        if len(images) == 1:
            return images[0]
        archive = output_dir / "converted-pages.zip"
        with zipfile.ZipFile(archive, "w", zipfile.ZIP_DEFLATED) as z:
            for p in images: z.write(p, p.name)
        return archive
    if slug == "merge-pdf":
        writer = PdfWriter()
        for path in uploaded_paths:
            reader = PdfReader(path.path)
            for page in reader.pages: writer.add_page(page)
        output = output_dir / "merged.pdf"
        with open(output, "wb") as f: writer.write(f)
        return output
    if slug == "split-pdf":
        reader = PdfReader(source.path)
        archive = output_dir / "split-pages.zip"
        with zipfile.ZipFile(archive, "w", zipfile.ZIP_DEFLATED) as z:
            for i, page in enumerate(reader.pages):
                writer = PdfWriter(); writer.add_page(page)
                buf = io.BytesIO(); writer.write(buf)
                z.writestr("page-%d.pdf" % (i+1), buf.getvalue())
        return archive
    if slug == "compress-pdf":
        return _manual_pdf(source, output_dir, request)
    if slug == "rotate-pdf":
        angle = int(request.POST.get("angle") or 90)
        reader = PdfReader(source.path); writer = PdfWriter()
        for page in reader.pages:
            page.rotate(angle); writer.add_page(page)
        output = output_dir / "rotated.pdf"
        with open(output, "wb") as f: writer.write(f)
        return output
    if slug == "pdf-to-text":
        doc = pymupdf.open(source.path)
        output = output_dir / "extracted.txt"
        output.write_text("\n\n".join(p.get_text() for p in doc), encoding="utf-8")
        doc.close()
        return output
    if slug == "pdf-to-docx":
        doc = pymupdf.open(source.path); out_doc = Document()
        for i, page in enumerate(doc):
            if i: out_doc.add_page_break()
            text = page.get_text("text")
            for paragraph in text.split("\n"):
                if paragraph.strip(): out_doc.add_paragraph(paragraph)
        output = output_dir / "converted.docx"; out_doc.save(output); doc.close()
        return output
    if slug == "pdf-to-excel":
        doc = pymupdf.open(source.path); wb = Workbook(); ws = wb.active
        ws.title = "PDF Text"
        row = 1
        for page in doc:
            for line in page.get_text("text").splitlines():
                ws.cell(row=row, column=1, value=line); row += 1
        output = output_dir / "converted.xlsx"; wb.save(output); doc.close(); return output
    if slug == "pdf-to-powerpoint":
        doc = pymupdf.open(source.path); prs = Presentation()
        for page in doc:
            slide = prs.slides.add_slide(prs.slide_layouts[5])
            slide.shapes.title.text = "PDF Page %d" % (page.number + 1)
            box = slide.shapes.add_textbox(500000, 1200000, 8000000, 4000000)
            box.text_frame.text = page.get_text("text")
        output = output_dir / "converted.pptx"; prs.save(output); doc.close(); return output
    if slug == "pdf-to-html":
        doc = pymupdf.open(source.path)
        parts = ["<html><body>"]
        for page in doc: parts.append("<section>" + page.get_text("html") + "</section>")
        parts.append("</body></html>")
        output = output_dir / "converted.html"; output.write_text("".join(parts), encoding="utf-8"); doc.close(); return output
    if slug in ("merge-pdf","split-pdf","compress-pdf","rotate-pdf","pdf-to-text","pdf-to-docx","pdf-to-excel","pdf-to-powerpoint","pdf-to-html"):
        pass
    if slug in ("watermark-pdf","protect-pdf","unlock-pdf","organize-pdf","remove-pdf-pages","extract-pdf-pages","pdf-to-zip"):
        if slug == "watermark-pdf":
            doc = pymupdf.open(source.path); text = request.POST.get("watermark") or "CONFIDENTIAL"
            for page in doc:
                page.insert_text((72,72), text, fontsize=24, color=(0.8,0.2,0.2), overlay=True)
            output = output_dir / "watermarked.pdf"; doc.save(output); doc.close(); return output
        if slug == "protect-pdf":
            password = request.POST.get("password") or ""
            if not password: raise RuntimeError("A password is required.")
            doc = pymupdf.open(source.path); output = output_dir / "protected.pdf"
            doc.save(output, encryption=pymupdf.PDF_ENCRYPT_AES_256, owner_pw=password, user_pw=password)
            doc.close(); return output
        if slug == "unlock-pdf":
            password = request.POST.get("password") or ""
            doc = pymupdf.open(source.path)
            if doc.needs_pass and not doc.authenticate(password): raise RuntimeError("Incorrect PDF password.")
            output = output_dir / "unlocked.pdf"; doc.save(output); doc.close(); return output
        reader = PdfReader(source.path); writer = PdfWriter()
        pages = request.POST.get("pages") or ""
        selected = set()
        if pages:
            for part in pages.split(","):
                part = part.strip()
                if "-" in part:
                    a,b = part.split("-",1); selected.update(range(int(a)-1,int(b)))
                elif part.isdigit(): selected.add(int(part)-1)
        if slug == "organize-pdf":
            selected = set(range(len(reader.pages)-1,-1,-1))
        elif slug == "remove-pdf-pages":
            selected = set(range(len(reader.pages))) - selected
        elif slug == "extract-pdf-pages" and not selected:
            selected = set(range(len(reader.pages)))
        for i,page in enumerate(reader.pages):
            if i in selected: writer.add_page(page)
        output = output_dir / ("organized.pdf" if slug == "organize-pdf" else "selected-pages.pdf")
        with open(output,"wb") as f: writer.write(f)
        if slug == "pdf-to-zip":
            doc = pymupdf.open(source.path); archive = output_dir/"pdf-pages.zip"
            with zipfile.ZipFile(archive,"w",zipfile.ZIP_DEFLATED) as z:
                for i,page in enumerate(doc):
                    pix=page.get_pixmap(alpha=False); buf=io.BytesIO(); pix.save(buf, "png"); z.writestr("page-%d.png"%(i+1),buf.getvalue())
            doc.close(); return archive
        return output
    if slug == "html-to-pdf":
        return _libreoffice_convert(source, output_dir, "pdf")
    if slug in ("images-to-pdf","image-to-pdf","multiple-images-to-pdf"):
        images = []
        for path in uploaded_paths:
            im = _open_image(path.path).convert("RGB")
            if im.mode != "RGB": im = im.convert("RGB")
            images.append(im)
        if not images: raise RuntimeError("No valid images uploaded.")
        output = output_dir / "images.pdf"; images[0].save(output,"PDF",resolution=150.0,save_all=True,append_images=images[1:])
        return output
    image_targets = {
        "jpg-to-png":("png","PNG"), "png-to-jpg":("jpg","JPEG"), "png-to-webp":("webp","WEBP"),
        "webp-to-jpg":("jpg","JPEG"), "webp-to-png":("png","PNG"), "jpg-to-webp":("webp","WEBP"),
        "bmp-to-jpg":("jpg","JPEG"), "bmp-to-png":("png","PNG"), "tiff-to-jpg":("jpg","JPEG"),
        "tiff-to-png":("png","PNG"), "heic-to-jpg":("jpg","JPEG"),
    }
    if slug in image_targets:
        suffix, fmt = image_targets[slug]
        im = _open_image(source.path)
        if fmt == "JPEG": im = im.convert("RGB")
        output = output_dir / ("converted." + suffix)
        im.save(output, format=fmt, quality=92, optimize=True)
        return output
    if slug in ("resize-image","crop-image","rotate-image","flip-image","compress-image","image-metadata"):
        im = _open_image(source.path)
        if slug == "resize-image":
            width = int(request.POST.get("width") or im.width)
            height = int(request.POST.get("height") or im.height)
            im = im.resize((max(1,width),max(1,height)), Image.Resampling.LANCZOS)
            output = output_dir / ("resized"+ext)
            im.save(output)
            return output
        if slug == "crop-image":
            x=int(request.POST.get("x") or 0); y=int(request.POST.get("y") or 0)
            width=int(request.POST.get("width") or im.width); height=int(request.POST.get("height") or im.height)
            output = output_dir / ("cropped"+ext); im.crop((x,y,x+width,y+height)).save(output); return output
        if slug == "rotate-image":
            angle=int(request.POST.get("angle") or 90)
            output = output_dir / ("rotated"+ext); im.rotate(-angle,expand=True).save(output); return output
        if slug == "flip-image":
            mode=request.POST.get("direction") or "horizontal"
            im = im.transpose(Image.Transpose.FLIP_LEFT_RIGHT if mode=="horizontal" else Image.Transpose.FLIP_TOP_BOTTOM)
            output=output_dir/("flipped"+ext); im.save(output); return output
        if slug == "compress-image":
            return _manual_image(source, output_dir, request)
        output = output_dir / "metadata.txt"
        output.write_text("Filename: %s\nFormat: %s\nSize: %d bytes\nDimensions: %dx%d\n" % (source.name,im.format or "",Path(source.path).stat().st_size,im.width,im.height),encoding="utf-8")
        return output
    if slug in ("merge-images","combine-images-horizontal","combine-images-vertical"):
        images=[_open_image(p.path).convert("RGBA") for p in uploaded_paths]
        if slug=="combine-images-vertical":
            w=max(i.width for i in images); h=sum(i.height for i in images); canvas=Image.new("RGBA",(w,h),(255,255,255,0)); y=0
            for im in images: canvas.alpha_composite(im,(0,y)); y+=im.height
        else:
            w=sum(i.width for i in images); h=max(i.height for i in images); canvas=Image.new("RGBA",(w,h),(255,255,255,0)); x=0
            for im in images: canvas.alpha_composite(im,(x,0)); x+=im.width
        output=output_dir/"merged.png"; canvas.save(output,"PNG"); return output
    if slug=="qr-to-png":
        try:
            import qrcode
        except ImportError:
            raise RuntimeError("qrcode is not installed. Run: pip install qrcode[pil]")
        text=Path(source.path).read_text(encoding="utf-8",errors="replace")
        output=output_dir/"qr-code.png"; qrcode.make(text).save(output); return output
    if slug in ("doc-to-docx","docx-to-doc","doc-to-pdf","docx-to-pdf","xlsx-to-pdf","pptx-to-pdf","txt-to-pdf","rtf-to-pdf"):
        target = {"doc-to-docx":"docx","docx-to-doc":"doc","doc-to-pdf":"pdf","docx-to-pdf":"pdf","xlsx-to-pdf":"pdf","pptx-to-pdf":"pdf","txt-to-pdf":"pdf","rtf-to-pdf":"pdf"}[slug]
        return _libreoffice_convert(source, output_dir, target)
    if slug=="docx-to-text":
        doc=Document(source.path); output=output_dir/"document.txt"
        output.write_text("\n".join(p.text for p in doc.paragraphs),encoding="utf-8"); return output
    if slug=="docx-to-html":
        doc=Document(source.path); parts=["<html><body>"]
        parts.extend("<p>"+p.text.replace("&","&amp;").replace("<","&lt;")+"</p>" for p in doc.paragraphs)
        parts.append("</body></html>")
        output=output_dir/"document.html"; output.write_text("".join(parts),encoding="utf-8"); return output
    if slug=="xlsx-to-csv":
        from openpyxl import load_workbook
        wb=load_workbook(source.path,data_only=True); ws=wb.active
        output=output_dir/"converted.csv"
        with open(output,"w",encoding="utf-8-sig",newline="") as f:
            writer=csv.writer(f)
            for row in ws.iter_rows(values_only=True): writer.writerow(row)
        return output
    if slug=="csv-to-xlsx":
        wb=Workbook(); ws=wb.active
        with open(source.path,"r",encoding="utf-8-sig",newline="") as f:
            for row in csv.reader(f): ws.append(row)
        output=output_dir/"converted.xlsx"; wb.save(output); return output
    if slug=="csv-to-json":
        with open(source.path,"r",encoding="utf-8-sig",newline="") as f:
            rows=list(csv.DictReader(f))
        output=output_dir/"converted.json"; output.write_text(json.dumps(rows,ensure_ascii=False,indent=2),encoding="utf-8"); return output
    if slug=="json-to-csv":
        data=json.loads(Path(source.path).read_text(encoding="utf-8"))
        if not isinstance(data,list) or not data or not all(isinstance(x,dict) for x in data): raise RuntimeError("JSON must contain a non-empty array of objects.")
        output=output_dir/"converted.csv"
        with open(output,"w",encoding="utf-8-sig",newline="") as f:
            writer=csv.DictWriter(f,fieldnames=list(dict.fromkeys(k for row in data for k in row)))
            writer.writeheader(); writer.writerows(data)
        return output
    if slug=="json-to-xml":
        data=json.loads(Path(source.path).read_text(encoding="utf-8"))
        root=ET.Element("root")
        def add(parent,value,name="item"):
            if isinstance(value,list):
                for child in value: add(parent,child,name)
            elif isinstance(value,dict):
                node=ET.SubElement(parent,name)
                for k,v in value.items(): add(node,v,str(k))
            else:
                node=ET.SubElement(parent,name); node.text="" if value is None else str(value)
        add(root,data)
        output=output_dir/"converted.xml"; ET.ElementTree(root).write(output,encoding="utf-8",xml_declaration=True); return output
    if slug=="xml-to-json":
        root=ET.parse(source.path).getroot()
        def xml_obj(node):
            children=list(node)
            if not children: return node.text or ""
            return {child.tag:xml_obj(child) for child in children}
        output=output_dir/"converted.json"; output.write_text(json.dumps({root.tag:xml_obj(root)},ensure_ascii=False,indent=2),encoding="utf-8"); return output
    if slug=="xml-to-csv":
        root=ET.parse(source.path).getroot()
        rows=[]
        for child in list(root):
            rows.append({grand.tag:grand.text or "" for grand in list(child)})
            if not rows[-1]: rows[-1]={child.tag:child.text or ""}
        output=output_dir/"converted.csv"
        with open(output,"w",encoding="utf-8-sig",newline="") as f:
            writer=csv.DictWriter(f,fieldnames=list(dict.fromkeys(k for row in rows for k in row)))
            writer.writeheader(); writer.writerows(rows)
        return output
    if slug=="csv-to-xml":
        with open(source.path,"r",encoding="utf-8-sig",newline="") as f:
            rows=list(csv.DictReader(f))
        root=ET.Element("rows")
        for row in rows:
            item=ET.SubElement(root,"row")
            for key,value in row.items():
                node=ET.SubElement(item,str(key).strip().replace(" ","_") or "field"); node.text=str(value)
        output=output_dir/"converted.xml"; ET.ElementTree(root).write(output,encoding="utf-8",xml_declaration=True); return output
    video_formats={
        "mp4-to-avi":("avi","mpeg4","mp3"),"mp4-to-webm":("webm","libvpx-vp9","libopus"),
        "mp4-to-mov":("mov","libx264","aac"),"mov-to-mp4":("mp4","libx264","aac"),
        "avi-to-mp4":("mp4","libx264","aac"),"mkv-to-mp4":("mp4","libx264","aac"),
        "webm-to-mp4":("mp4","libx264","aac"),
    }
    if slug in video_formats:
        suffix,vcodec,acodec=video_formats[slug]
        output=output_dir/("converted."+suffix)
        _run_ffmpeg(["-i",source.path,"-vcodec",vcodec,"-acodec",acodec,str(output)])
        return output
    if slug in ("video-to-mp3","video-to-audio","audio-to-mp3","wav-to-mp3","m4a-to-mp3","flac-to-mp3","aac-to-mp3","compress-audio"):
        output=output_dir/"converted.mp3"
        bitrate=request.POST.get("bitrate") or "192k"
        _run_ffmpeg(["-i",source.path,"-vn","-codec:a","libmp3lame","-b:a",bitrate,str(output)])
        return output
    if slug=="mp3-to-wav":
        output=output_dir/"converted.wav"; _run_ffmpeg(["-i",source.path,str(output)]); return output
    if slug=="mp3-to-aac":
        output=output_dir/"converted.aac"; _run_ffmpeg(["-i",source.path,"-codec:a","aac",str(output)]); return output
    if slug=="trim-audio":
        start=request.POST.get("start") or "0"; end=request.POST.get("end") or ""
        args=["-i",source.path,"-ss",start]
        if end: args += ["-to",end]
        output=output_dir/("trimmed"+ext); args += [str(output)]
        _run_ffmpeg(args); return output
    if slug=="video-to-gif":
        output=output_dir/"converted.gif"
        _run_ffmpeg(["-i",source.path,"-vf","fps=10,scale=480:-1:flags=lanczos","-loop","0",str(output)])
        return output
    if slug=="compress-video":
        output=output_dir/"compressed.mp4"
        crf=request.POST.get("quality") or "28"
        _run_ffmpeg(["-i",source.path,"-vcodec","libx264","-crf",crf,"-preset","medium","-acodec","aac",str(output)])
        return output
    if slug=="resize-video":
        width=request.POST.get("width") or "-2"; height=request.POST.get("height") or "-2"
        output=output_dir/"resized.mp4"
        _run_ffmpeg(["-i",source.path,"-vf","scale=%s:%s"%(width,height),"-c:a","copy",str(output)])
        return output
    if slug=="trim-video":
        start=request.POST.get("start") or "0"; end=request.POST.get("end") or ""
        args=["-i",source.path,"-ss",start]
        if end: args += ["-to",end]
        output=output_dir/"trimmed.mp4"; args += ["-c","copy",str(output)]
        _run_ffmpeg(args); return output
    if slug=="video-thumbnail":
        timestamp=request.POST.get("timestamp") or "00:00:01"
        output=output_dir/"thumbnail.jpg"
        _run_ffmpeg(["-i",source.path,"-ss",timestamp,"-frames:v","1",str(output)])
        return output
    if slug in ("create-zip","compress-files"):
        archive=output_dir/"files.zip"
        with zipfile.ZipFile(archive,"w",zipfile.ZIP_DEFLATED) as z:
            for p in uploaded_paths: z.write(p.path,_safe_name(p.name))
        return archive
    if slug=="extract-zip":
        archive=output_dir/"extracted-files.zip"
        members=_safe_extract_zip(source.path,output_dir)
        with zipfile.ZipFile(source.path) as zin, zipfile.ZipFile(archive,"w",zipfile.ZIP_DEFLATED) as zout:
            for m in members:
                if not m.is_dir():
                    zout.writestr(Path(m.filename).name,zin.read(m))
        return archive
    if slug in ("create-tar","create-targz"):
        mode="w:gz" if slug=="create-targz" else "w"
        archive=output_dir/("files.tar.gz" if mode=="w:gz" else "files.tar")
        with tarfile.open(archive,mode) as tf:
            for p in uploaded_paths: tf.add(p.path,arcname=_safe_name(p.name))
        return archive
    if slug in ("extract-tar","extract-targz","extract-7z","extract-rar"):
        if slug=="extract-7z":
            try:
                import py7zr
            except ImportError:
                raise RuntimeError("7Z support requires py7zr. Install with: pip install py7zr")
            archive=output_dir/"extracted.7z"
            with py7zr.SevenZipFile(source.path,"r") as z:
                names=[m.filename for m in z.list()]
                if len(names)>1000 or sum(getattr(m,"uncompressed",0) or 0 for m in z.list())>1024*1024*1024: raise RuntimeError("Archive is too large or contains too many entries.")
                for name in names:
                    if Path(name).is_absolute() or ".." in Path(name).parts: raise RuntimeError("Unsafe archive path detected.")
                z.extractall(output_dir/"safe")
            with zipfile.ZipFile(archive,"w",zipfile.ZIP_DEFLATED) as out:
                safe=output_dir/"safe"
                for p in safe.rglob("*"):
                    if p.is_file(): out.write(p,p.relative_to(safe).as_posix())
            return archive
        if slug=="extract-rar":
            try:
                import rarfile
            except ImportError:
                raise RuntimeError("RAR support requires rarfile and an external unrar executable.")
            with rarfile.RarFile(source.path) as z:
                names=z.namelist()
                if len(names)>1000: raise RuntimeError("Archive contains too many entries.")
                for name in names:
                    if Path(name).is_absolute() or ".." in Path(name).parts: raise RuntimeError("Unsafe archive path detected.")
                z.extractall(output_dir/"safe")
            archive=output_dir/"extracted-rar.zip"
            with zipfile.ZipFile(archive,"w",zipfile.ZIP_DEFLATED) as out:
                for p in (output_dir/"safe").rglob("*"):
                    if p.is_file(): out.write(p,p.relative_to(output_dir/"safe").as_posix())
            return archive
        archive=output_dir/"extracted-tar.zip"
        mode="r:gz" if slug=="extract-targz" else "r:"
        with tarfile.open(source.path,mode) as tf:
            members=tf.getmembers()
            if len(members)>1000: raise RuntimeError("Archive contains too many entries.")
            total=sum(m.size for m in members)
            if total>1024*1024*1024: raise RuntimeError("Archive is too large to extract safely.")
            for m in members:
                target=Path(m.name)
                if target.is_absolute() or ".." in target.parts: raise RuntimeError("Unsafe archive path detected.")
            with zipfile.ZipFile(archive,"w",zipfile.ZIP_DEFLATED) as out:
                for m in members:
                    if m.isfile():
                        f=tf.extractfile(m)
                        if f: out.writestr(Path(m.name).name,f.read())
        return archive
    raise RuntimeError("This tool is listed but its processing engine is not available yet.")

@require_POST
def process_file(request, slug):
    tool = next((t for t in TOOLS if t["slug"] == slug), None)
    if not tool: raise Http404("Tool not found")
    uploaded = request.FILES.getlist("files")
    if not uploaded:
        return JsonResponse({"error":"Please select at least one file."}, status=400)
    max_bytes = settings.MAX_UPLOAD_MB * 1024 * 1024
    max_total_bytes = settings.MAX_TOTAL_UPLOAD_MB * 1024 * 1024
    if len(uploaded) > settings.MAX_UPLOAD_FILES:
        return JsonResponse({"error":"Too many files were uploaded."}, status=400)
    if any(f.size > max_bytes for f in uploaded):
        return JsonResponse({"error":f"Each file must be under {settings.MAX_UPLOAD_MB} MB."}, status=400)
    if sum(f.size for f in uploaded) > max_total_bytes:
        return JsonResponse({"error":f"Combined uploads must be under {settings.MAX_TOTAL_UPLOAD_MB} MB."}, status=400)
    if not tool.get("multiple") and len(uploaded) != 1:
        return JsonResponse({"error":"This tool accepts one file at a time."}, status=400)
    allowed = tool["accept"]
    allowed_extensions = allowed.lower().split(",")
    if allowed != "*" and any(not any(Path(f.name).name.lower().endswith(extension) for extension in allowed_extensions) for f in uploaded):
        return JsonResponse({"error":"One or more files have an unsupported extension."}, status=400)
    for f in uploaded:
        suffix=Path(f.name).suffix.lower()
        head=f.read(8); f.seek(0)
        if suffix==".pdf" and not head.startswith(b"%PDF"):
            return JsonResponse({"error":"The uploaded PDF content is invalid."},status=400)
        if suffix in (".jpg",".jpeg",".png",".webp",".bmp",".gif",".tif",".tiff",".heic",".heif"):
            try:
                with Image.open(f) as im: im.verify()
            except Exception:
                return JsonResponse({"error":"The uploaded image content is invalid."},status=400)
            f.seek(0)
    tmp = None
    try:
        tmp = _new_temp_dir()
        paths = []
        for f in uploaded:
            original_name = _safe_name(f.name)
            extension = Path(original_name).suffix.lower()
            if original_name.lower().endswith(".tar.gz"):
                extension = ".tar.gz"
            p = tmp / (uuid.uuid4().hex + extension)
            with open(p, "wb") as out:
                for chunk in f.chunks(): out.write(chunk)
            paths.append(type("LocalFile", (), {"path":str(p),"name":original_name})())
        result = Path(_convert(slug, paths, tmp, request)).resolve()
        if os.path.commonpath((str(tmp.resolve()), str(result))) != str(tmp.resolve()) or not result.is_file():
            raise RuntimeError("The conversion did not produce a valid output file.")
        output_name = _safe_name(result.name)
        output_suffix = result.suffix.lower()
        published = tmp / (uuid.uuid4().hex + output_suffix)
        result.replace(published)
        original_size = sum(f.size for f in uploaded)
        output_size = published.stat().st_size
        saved = max(0, original_size - output_size)
        percentage = round((saved / original_size * 100), 2) if original_size else 0
        target_mb = request.POST.get("target_mb")
        target_met = None
        target_message = None
        if target_mb:
            try:
                target_met = output_size <= float(target_mb) * 1024 * 1024
                target_message = "Target size achieved." if target_met else "Target size was not achievable; the smallest practical output is shown."
            except (TypeError, ValueError):
                target_met = None
        for child in tmp.iterdir():
            if child not in (published, tmp / ".created", tmp / ".processing"):
                if child.is_dir() and not child.is_symlink():
                    shutil.rmtree(child, ignore_errors=True)
                else:
                    child.unlink(missing_ok=True)
        (tmp / ".processing").touch()
        (tmp / ".created").touch()
        (tmp / ".processing").unlink(missing_ok=True)
        token = signing.dumps(
            {"directory":tmp.name,"file":published.name,"name":output_name},
            salt="tools.temporary-download",
            compress=True,
        )
        return JsonResponse({
            "status":"completed","download_url":f"/download/{token}/","output_name":output_name,
            "original_size":original_size,"output_size":output_size,"saved_size":saved,"compression_percentage":percentage,
            "target_met":target_met,"target_message":target_message
        })
    except Exception as exc:
        _remove_temp_dir(tmp)
        return JsonResponse({"status":"failed","error":_conversion_error_message(exc)}, status=400)

def download_file(request, token):
    try:
        payload = signing.loads(token, salt="tools.temporary-download", max_age=_retention_seconds())
    except signing.BadSignature:
        raise Http404("Download unavailable")
    if not isinstance(payload, dict):
        raise Http404("Download unavailable")
    directory_name = payload.get("directory", "")
    filename = payload.get("file", "")
    download_name = payload.get("name", "convertx-output")
    if not re.fullmatch(r"[0-9a-f]{32}", directory_name) or not re.fullmatch(r"[0-9a-f]{32}\.[a-z0-9]{1,10}", filename):
        raise Http404("Download unavailable")
    temp_directory = _temp_root() / directory_name
    output_path = temp_directory / filename
    if not output_path.is_file() or output_path.is_symlink():
        raise Http404("Download unavailable")
    try:
        file_handle = output_path.open("rb")
    except OSError:
        raise Http404("Download unavailable")
    return TemporaryFileResponse(file_handle, as_attachment=True, filename=_safe_name(download_name), temp_directory=temp_directory)

class TemporaryFileCleanupMiddleware:
    def __init__(self, get_response):
        self.get_response = get_response

    def __call__(self, request):
        cleanup_expired_temp_dirs()
        return self.get_response(request)

