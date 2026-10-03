"""
Django settings for EzGarden PWA.

Project:
EzGarden Smart Irrigation and Fertilisation System

System:
- Django PWA
- Local MySQL Database
- Online PostgreSQL Database
- ESP32
- Soil Moisture Sensor
- Irrigation System
- Fertilisation System

This settings file supports BOTH:

1. LOCAL DEVELOPMENT
   - MySQL
   - HTTP
   - localhost / local IPv4

2. ONLINE DEPLOYMENT
   - Render
   - PostgreSQL
   - HTTPS
   - Installable PWA
"""

from pathlib import Path
import os

import dj_database_url


# ============================================================
# BASE DIRECTORY
# ============================================================

BASE_DIR = Path(__file__).resolve().parent.parent


# ============================================================
# ENVIRONMENT
# ============================================================

# Render automatically provides RENDER.
# If RENDER exists, EzGarden is running online.
# Otherwise, it is running locally.

IS_RENDER = bool(
    os.environ.get("RENDER")
)


# ============================================================
# SECURITY
# ============================================================

# LOCAL:
# Uses fallback development key.
#
# ONLINE:
# SECRET_KEY must be stored as a Render environment variable.

SECRET_KEY = os.environ.get(
    "SECRET_KEY",
    "django-insecure-ezgarden-local-development-only"
)


# ============================================================
# DEBUG MODE
# ============================================================

# LOCAL  -> True
# RENDER -> False

DEBUG = not IS_RENDER


# ============================================================
# ALLOWED HOSTS
# ============================================================

ALLOWED_HOSTS = [
    "127.0.0.1",
    "localhost",
    "0.0.0.0",
]


# ============================================================
# RENDER HOST
# ============================================================

RENDER_EXTERNAL_HOSTNAME = os.environ.get(
    "RENDER_EXTERNAL_HOSTNAME"
)

if RENDER_EXTERNAL_HOSTNAME:

    ALLOWED_HOSTS.append(
        RENDER_EXTERNAL_HOSTNAME
    )


# ============================================================
# LOCAL NETWORK ACCESS
# ============================================================
#
# During local development we allow local-network access.
#
# This allows:
#
# Laptop
# ESP32
# Phone
#
# to communicate while testing on the same Wi-Fi.
#
# ============================================================

if not IS_RENDER:

    ALLOWED_HOSTS.append("*")


# ============================================================
# CSRF TRUSTED ORIGINS
# ============================================================

CSRF_TRUSTED_ORIGINS = []


if RENDER_EXTERNAL_HOSTNAME:

    CSRF_TRUSTED_ORIGINS.append(
        f"https://{RENDER_EXTERNAL_HOSTNAME}"
    )


# Optional custom production URL.
#
# Later, if you buy a domain such as:
#
# https://ezgarden.com
#
# set EZGARDEN_URL in Render.

EZGARDEN_URL = os.environ.get(
    "EZGARDEN_URL"
)


if EZGARDEN_URL:

    EZGARDEN_URL = (
        EZGARDEN_URL
        .strip()
        .rstrip("/")
    )

    if EZGARDEN_URL.startswith(
        "https://"
    ):

        CSRF_TRUSTED_ORIGINS.append(
            EZGARDEN_URL
        )

        custom_host = (
            EZGARDEN_URL
            .replace(
                "https://",
                ""
            )
        )

        if custom_host not in ALLOWED_HOSTS:

            ALLOWED_HOSTS.append(
                custom_host
            )


# ============================================================
# APPLICATIONS
# ============================================================

INSTALLED_APPS = [

    # Django applications

    "django.contrib.admin",
    "django.contrib.auth",
    "django.contrib.contenttypes",
    "django.contrib.sessions",
    "django.contrib.messages",
    "django.contrib.staticfiles",

    # EzGarden

    "app",
]


# ============================================================
# MIDDLEWARE
# ============================================================

MIDDLEWARE = [

    # Security

    "django.middleware.security.SecurityMiddleware",

    # WhiteNoise
    #
    # Allows Render to serve:
    #
    # CSS
    # JavaScript
    # manifest.json
    # PWA icons
    # static images

    "whitenoise.middleware.WhiteNoiseMiddleware",

    # Django middleware

    "django.contrib.sessions.middleware.SessionMiddleware",

    "django.middleware.common.CommonMiddleware",

    "django.middleware.csrf.CsrfViewMiddleware",

    "django.contrib.auth.middleware.AuthenticationMiddleware",

    "django.contrib.messages.middleware.MessageMiddleware",

    "django.middleware.clickjacking.XFrameOptionsMiddleware",
]


# ============================================================
# ROOT URL
# ============================================================

ROOT_URLCONF = "mysite.urls"


# ============================================================
# TEMPLATE SETTINGS
# ============================================================

TEMPLATES = [

    {

        "BACKEND":
            "django.template.backends.django.DjangoTemplates",

        # Templates are stored inside:
        #
        # app/templates/app/

        "DIRS": [],

        "APP_DIRS": True,

        "OPTIONS": {

            "context_processors": [

                "django.template.context_processors.request",

                "django.contrib.auth.context_processors.auth",

                "django.contrib.messages.context_processors.messages",

            ],

        },

    },

]


# ============================================================
# WSGI
# ============================================================

WSGI_APPLICATION = "mysite.wsgi.application"


# ============================================================
# DATABASE
# ============================================================
#
# EzGarden automatically chooses the correct database.
#
# LOCAL:
#
#     MySQL
#
# ONLINE:
#
#     Render PostgreSQL
#
# ============================================================

DATABASE_URL = os.environ.get(
    "DATABASE_URL"
)


if DATABASE_URL:

    # ========================================================
    # ONLINE DATABASE
    # ========================================================
    #
    # Render provides DATABASE_URL.
    #
    # ========================================================

    DATABASES = {

        "default":
            dj_database_url.config(

                default=DATABASE_URL,

                conn_max_age=600,

                conn_health_checks=True,

                ssl_require=True,

            )

    }


else:

    # ========================================================
    # LOCAL DATABASE
    # ========================================================
    #
    # Keeps your existing MySQL database.
    #
    # ========================================================

    DATABASES = {

        "default": {

            "ENGINE":
                "django.db.backends.mysql",

            "NAME":
                os.environ.get(
                    "MYSQL_DATABASE",
                    "ezgarden_db"
                ),

            "USER":
                os.environ.get(
                    "MYSQL_USER",
                    "root"
                ),

            "PASSWORD":
                os.environ.get(
                    "MYSQL_PASSWORD",
                    ""
                ),

            "HOST":
                os.environ.get(
                    "MYSQL_HOST",
                    "127.0.0.1"
                ),

            "PORT":
                os.environ.get(
                    "MYSQL_PORT",
                    "3306"
                ),

            "OPTIONS": {

                "charset":
                    "utf8mb4",

            },

        }

    }


# ============================================================
# PASSWORD VALIDATION
# ============================================================

AUTH_PASSWORD_VALIDATORS = [

    {

        "NAME":
            "django.contrib.auth.password_validation.UserAttributeSimilarityValidator",

    },

    {

        "NAME":
            "django.contrib.auth.password_validation.MinimumLengthValidator",

    },

    {

        "NAME":
            "django.contrib.auth.password_validation.CommonPasswordValidator",

    },

    {

        "NAME":
            "django.contrib.auth.password_validation.NumericPasswordValidator",

    },

]


# ============================================================
# LANGUAGE
# ============================================================

LANGUAGE_CODE = "en-us"


# ============================================================
# TIME ZONE
# ============================================================
#
# EzGarden is used in Malaysia.
#
# Important for:
#
# - Irrigation schedules
# - Fertilisation schedules
# - Monthly fertilisation
# - 3 month fertilisation
# - 6 month fertilisation
# - Annual fertilisation
#
# ============================================================

TIME_ZONE = "Asia/Kuala_Lumpur"

USE_I18N = True

USE_TZ = True


# ============================================================
# STATIC FILES
# ============================================================
#
# Used for:
#
# CSS
# JavaScript
# manifest.json
# PWA icons
# images
#
# ============================================================

STATIC_URL = "/static/"

STATICFILES_DIRS = []

STATIC_ROOT = BASE_DIR / "staticfiles"


# ============================================================
# STATIC FILE STORAGE
# ============================================================
#
# WhiteNoise handles production static files.
#
# ============================================================

STORAGES = {

    "default": {

        "BACKEND":
            "django.core.files.storage.FileSystemStorage",

    },

    "staticfiles": {

        "BACKEND":
            "whitenoise.storage.CompressedManifestStaticFilesStorage",

    },

}


# ============================================================
# MEDIA FILES
# ============================================================

MEDIA_URL = "/media/"

MEDIA_ROOT = BASE_DIR / "media"


# ============================================================
# DEFAULT PRIMARY KEY
# ============================================================

DEFAULT_AUTO_FIELD = (
    "django.db.models.BigAutoField"
)


# ============================================================
# LOGIN / LOGOUT
# ============================================================

LOGIN_URL = "/login/"

LOGIN_REDIRECT_URL = "/"

LOGOUT_REDIRECT_URL = "/login/"


# ============================================================
# SESSION SETTINGS
# ============================================================

# Keep user logged in after closing browser.

SESSION_EXPIRE_AT_BROWSER_CLOSE = False


# Session lifetime = 14 days

SESSION_COOKIE_AGE = (
    60 * 60 * 24 * 14
)


# Update session activity.

SESSION_SAVE_EVERY_REQUEST = True


# ============================================================
# COOKIE / HTTPS SETTINGS
# ============================================================
#
# LOCAL:
#
# HTTP is allowed.
#
# ONLINE:
#
# HTTPS is required.
#
# ============================================================

if IS_RENDER:

    SESSION_COOKIE_SECURE = True

    CSRF_COOKIE_SECURE = True

    SECURE_SSL_REDIRECT = True

    # Render terminates HTTPS at its proxy.
    # This tells Django the original request was HTTPS.

    SECURE_PROXY_SSL_HEADER = (
        "HTTP_X_FORWARDED_PROTO",
        "https"
    )


else:

    SESSION_COOKIE_SECURE = False

    CSRF_COOKIE_SECURE = False

    SECURE_SSL_REDIRECT = False


# ============================================================
# HTTPS SECURITY
# ============================================================

if IS_RENDER:

    SECURE_HSTS_SECONDS = (
        60 * 60 * 24 * 365
    )

    SECURE_HSTS_INCLUDE_SUBDOMAINS = True

    SECURE_HSTS_PRELOAD = True


else:

    SECURE_HSTS_SECONDS = 0


# ============================================================
# OTHER SECURITY HEADERS
# ============================================================

SECURE_CONTENT_TYPE_NOSNIFF = True

X_FRAME_OPTIONS = "DENY"

SECURE_REFERRER_POLICY = (
    "strict-origin-when-cross-origin"
)


# ============================================================
# CSRF SETTINGS
# ============================================================
#
# Browser/PWA requests:
#
# Django CSRF protection remains enabled.
#
# ESP32:
#
# Your ESP32 API endpoints can continue using
# @csrf_exempt because ESP32 does not use Django's
# browser CSRF cookie system.
#
# ============================================================


# ============================================================
# MESSAGE STORAGE
# ============================================================

MESSAGE_STORAGE = (
    "django.contrib.messages.storage.session.SessionStorage"
)


# ============================================================
# FILE UPLOAD SETTINGS
# ============================================================

FILE_UPLOAD_PERMISSIONS = 0o644


# ============================================================
# EMAIL
# ============================================================
#
# EzGarden currently does not require outgoing email.
#
# ============================================================

EMAIL_BACKEND = (
    "django.core.mail.backends.console.EmailBackend"
)


# ============================================================
# LOGGING
# ============================================================
#
# Useful for checking:
#
# PWA
#   ↓
# Django
#   ↓
# Database
#
# and
#
# ESP32
#   ↓
# Django API
#
# ============================================================

LOGGING = {

    "version": 1,

    "disable_existing_loggers": False,

    "handlers": {

        "console": {

            "class":
                "logging.StreamHandler",

        },

    },

    "root": {

        "handlers": [
            "console"
        ],

        "level":
            "INFO",

    },

    "loggers": {

        "django": {

            "handlers": [
                "console"
            ],

            "level":
                "INFO",

            "propagate":
                False,

        },

    },

}