import os
import hashlib
import tempfile
from pathlib import Path
from django.core.exceptions import ImproperlyConfigured
from dotenv import load_dotenv

BASE_DIR = Path(__file__).resolve().parent.parent
load_dotenv(BASE_DIR / ".env")

SECRET_KEY = os.getenv("SECRET_KEY", "dev-only-change-me")
DEBUG = os.getenv("DEBUG", "True").lower() == "true"
ALLOWED_HOSTS = [x.strip() for x in os.getenv("ALLOWED_HOSTS", "127.0.0.1,localhost").split(",") if x.strip()]

INSTALLED_APPS = [
    "django.contrib.admin",
    "django.contrib.auth",
    "django.contrib.contenttypes",
    "django.contrib.sessions",
    "django.contrib.messages",
    "django.contrib.staticfiles",
    "tools",
]

MIDDLEWARE = [
    "django.middleware.security.SecurityMiddleware",
    "tools.views.TemporaryFileCleanupMiddleware",
    "django.contrib.sessions.middleware.SessionMiddleware",
    "django.middleware.common.CommonMiddleware",
    "django.middleware.csrf.CsrfViewMiddleware",
    "django.contrib.auth.middleware.AuthenticationMiddleware",
    "django.contrib.messages.middleware.MessageMiddleware",
    "django.middleware.clickjacking.XFrameOptionsMiddleware",
]

ROOT_URLCONF = "config.urls"
TEMPLATES = [{
    "BACKEND": "django.template.backends.django.DjangoTemplates",
    "DIRS": [BASE_DIR / "templates"],
    "APP_DIRS": True,
    "OPTIONS": {"context_processors": [
        "django.template.context_processors.request",
        "django.contrib.auth.context_processors.auth",
        "django.contrib.messages.context_processors.messages",
    ]},
}]
WSGI_APPLICATION = "config.wsgi.application"
ASGI_APPLICATION = "config.asgi.application"

DB_HOST = os.getenv("DB_HOST", "127.0.0.1")
DB_SSL_CA = os.getenv("DB_SSL_CA", "").strip()
DB_SSL_VERIFY_VALUE = os.getenv("DB_SSL_VERIFY")
IS_TIDB_CLOUD_HOST = "tidbcloud.com" in DB_HOST.lower()

if DB_SSL_VERIFY_VALUE is None:
    DB_SSL_VERIFY = IS_TIDB_CLOUD_HOST
elif DB_SSL_VERIFY_VALUE.strip().lower() in {"1", "true", "yes", "on"}:
    DB_SSL_VERIFY = True
elif DB_SSL_VERIFY_VALUE.strip().lower() in {"0", "false", "no", "off"}:
    DB_SSL_VERIFY = False
else:
    raise ImproperlyConfigured("DB_SSL_VERIFY must be a boolean value.")

if IS_TIDB_CLOUD_HOST and not DB_SSL_VERIFY:
    raise ImproperlyConfigured("TLS certificate verification cannot be disabled for TiDB Cloud.")
if DB_SSL_CA and not Path(DB_SSL_CA).is_file():
    raise ImproperlyConfigured("DB_SSL_CA must point to a readable CA certificate file.")

DATABASE_OPTIONS = {"charset": "utf8mb4"}
if DB_SSL_VERIFY:
    DATABASE_OPTIONS.update({
        "ssl_verify_cert": True,
        "ssl_verify_identity": True,
    })
    if DB_SSL_CA:
        DATABASE_OPTIONS["ssl_ca"] = DB_SSL_CA

DATABASES = {
    "default": {
        "ENGINE": "django.db.backends.mysql",
        "NAME": os.getenv("DB_NAME", "convertx_db"),
        "USER": os.getenv("DB_USER", ""),
        "PASSWORD": os.getenv("DB_PASSWORD", ""),
        "HOST": DB_HOST,
        "PORT": os.getenv("DB_PORT", "3306"),
        "OPTIONS": DATABASE_OPTIONS,
    }
}

AUTH_PASSWORD_VALIDATORS = []
LANGUAGE_CODE = "en-us"
TIME_ZONE = "Asia/Kolkata"
USE_I18N = True
USE_TZ = True

STATIC_URL = "static/"
STATICFILES_DIRS = [BASE_DIR / "static"]
STATIC_ROOT = BASE_DIR / "staticfiles"
MEDIA_URL = "media/"
MEDIA_ROOT = BASE_DIR / "media"

DEFAULT_AUTO_FIELD = "django.db.models.BigAutoField"
MAX_UPLOAD_MB = int(os.getenv("MAX_UPLOAD_MB", "100"))
MAX_TOTAL_UPLOAD_MB = int(os.getenv("MAX_TOTAL_UPLOAD_MB", "200"))
MAX_UPLOAD_FILES = int(os.getenv("MAX_UPLOAD_FILES", "20"))
FILE_RETENTION_HOURS = 1
TEMP_FILE_RETENTION_SECONDS = min(3600, max(1, int(os.getenv("TEMP_FILE_RETENTION_SECONDS", "3600"))))
TEMP_CONVERSION_ROOT = Path(os.getenv(
    "TEMP_CONVERSION_ROOT",
    str(Path(tempfile.gettempdir()) / ("convertx-" + hashlib.sha256(str(BASE_DIR).encode("utf-8")).hexdigest()[:12])),
))
MAX_IMAGE_PIXELS = int(os.getenv("MAX_IMAGE_PIXELS", "40000000"))
MAX_ARCHIVE_ENTRIES = int(os.getenv("MAX_ARCHIVE_ENTRIES", "1000"))
MAX_ARCHIVE_UNPACKED_MB = int(os.getenv("MAX_ARCHIVE_UNPACKED_MB", "256"))
MAX_OUTPUT_MB = int(os.getenv("MAX_OUTPUT_MB", "512"))
FFMPEG_BINARY = os.getenv("FFMPEG_BINARY", "").strip()
FFPROBE_BINARY = os.getenv("FFPROBE_BINARY", "").strip()
LIBREOFFICE_BINARY = os.getenv("LIBREOFFICE_BINARY", "").strip()
UNRAR_BINARY = os.getenv("UNRAR_BINARY", "").strip()

# Admin-only authentication is enabled; public tools do not require user accounts.
