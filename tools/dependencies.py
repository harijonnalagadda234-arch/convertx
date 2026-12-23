import shutil
from pathlib import Path

from django.conf import settings


def resolve_executable(setting_name, candidates):
    configured = str(getattr(settings, setting_name, "") or "").strip()
    if configured:
        resolved = shutil.which(configured)
        if resolved:
            return resolved
        configured_path = Path(configured).expanduser()
        if configured_path.is_file():
            return str(configured_path.resolve())
        return None

    for candidate in candidates:
        resolved = shutil.which(candidate)
        if resolved:
            return resolved
    return None


def converter_executables():
    return {
        "FFmpeg": resolve_executable("FFMPEG_BINARY", ("ffmpeg", "ffmpeg.exe")),
        "FFprobe": resolve_executable("FFPROBE_BINARY", ("ffprobe", "ffprobe.exe")),
        "LibreOffice": resolve_executable(
            "LIBREOFFICE_BINARY",
            ("soffice", "soffice.exe", "libreoffice", "libreoffice.exe"),
        ),
        "RAR extractor": resolve_executable(
            "UNRAR_BINARY",
            ("unrar", "unrar.exe", "unar", "unar.exe", "bsdtar", "bsdtar.exe", "7z", "7z.exe", "7zz", "7zz.exe"),
        ),
    }


def configure_rar_extractor(rarfile_module, executable):
    executable_name = Path(executable).name.lower()
    if executable_name.endswith(".exe"):
        executable_name = executable_name[:-4]

    tools = {
        "unrar": ("UNRAR_TOOL", "unrar"),
        "unar": ("UNAR_TOOL", "unar"),
        "bsdtar": ("BSDTAR_TOOL", "bsdtar"),
        "7z": ("SEVENZIP_TOOL", "sevenzip"),
        "7zz": ("SEVENZIP2_TOOL", "sevenzip2"),
    }
    tool_name = next(
        (name for name in tools if executable_name == name),
        "unrar",
    )
    attribute, selected = tools[tool_name]
    setattr(rarfile_module, attribute, executable)
    options = {
        "unrar": selected == "unrar",
        "unar": selected == "unar",
        "bsdtar": selected == "bsdtar",
        "sevenzip": selected == "sevenzip",
        "sevenzip2": selected == "sevenzip2",
        "force": True,
    }
    try:
        rarfile_module.tool_setup(**options)
    except rarfile_module.RarCannotExec as exc:
        raise RuntimeError("The configured RAR extractor could not be started.") from exc
