
"""
Django settings for EzGarden PWA.

Project:
EzGarden Smart Irrigation and Fertilisation System

System:
- Django PWA
- AWS RDS MySQL
- Local MySQL Database
- Render PostgreSQL (migration backup)
- ESP32
- Soil Moisture Sensor
- Irrigation System
- Fertilisation System

Database selection priority:
1. AWS RDS MySQL
2. Render PostgreSQL
3. Local MySQL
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

IS_RENDER = bool(os.environ.get("RENDER"))


# ============================================================
# SECURITY
# ============================================================

SECRET_KEY = os.environ.get(
    "SECRET_KEY",
    "django-insecure-ezgarden-local-development-only"
)


# ============================================================
# DEBUG MODE
# ============================================================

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
    ALLOWED_HOSTS.append(RENDER_EXTERNAL_HOSTNAME)


# ============================================================
# LOCAL NETWORK ACCESS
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


EZGARDEN_URL = os.environ.get("EZGARDEN_URL")

if EZGARDEN_URL:

    EZGARDEN_URL = EZGARDEN_URL.strip().rstrip("/")

    if EZGARDEN_URL.startswith("https://"):

        CSRF_TRUSTED_ORIGINS.append(EZGARDEN_URL)

        custom_host = EZGARDEN_URL.replace(
            "https://",
            ""
        )

        if custom_host not in ALLOWED_HOSTS:
            ALLOWED_HOSTS.append(custom_host)


# ============================================================
# APPLICATIONS
# ============================================================

INSTALLED_APPS = [

    "django.contrib.admin",
    "django.contrib.auth",
    "django.contrib.contenttypes",
    "django.contrib.sessions",
    "django.contrib.messages",
    "django.contrib.staticfiles",

    "app",

]


# ============================================================
# MIDDLEWARE
# ============================================================

MIDDLEWARE = [

    "django.middleware.security.SecurityMiddleware",

    "whitenoise.middleware.WhiteNoiseMiddleware",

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
# DATABASE CONFIGURATION
# ============================================================

DATABASE_URL = os.environ.get("DATABASE_URL")

AWS_DB_HOST = os.environ.get("AWS_DB_HOST")

AWS_DB_SSL_CA = os.environ.get("AWS_DB_SSL_CA")


if AWS_DB_HOST:

    # ========================================================
    # AWS RDS MYSQL
    # ========================================================

    AWS_MYSQL_OPTIONS = {
        "charset": "utf8mb4",
    }

    # Enable certificate verification when the RDS CA
    # certificate path is configured.

    if AWS_DB_SSL_CA:
        AWS_MYSQL_OPTIONS["ssl"] = {
            "ca": AWS_DB_SSL_CA,
        }

    DATABASES = {

        "default": {

            "ENGINE": "django.db.backends.mysql",

            "NAME": os.environ.get(
                "AWS_DB_NAME",
                "ezgarden"
            ),

            "USER": os.environ.get(
                "AWS_DB_USER",
                "admin"
            ),

            "PASSWORD": os.environ.get(
                "AWS_DB_PASSWORD",
                ""
            ),

            "HOST": AWS_DB_HOST,

            "PORT": os.environ.get(
                "AWS_DB_PORT",
                "3306"
            ),

            "OPTIONS": AWS_MYSQL_OPTIONS,

            "CONN_MAX_AGE": 60,

            "CONN_HEALTH_CHECKS": True,

        }

    }


elif DATABASE_URL:

    # ========================================================
    # RENDER POSTGRESQL
    # ========================================================

    DATABASES = {

        "default": dj_database_url.config(

            default=DATABASE_URL,

            conn_max_age=0,

            conn_health_checks=True,

            ssl_require=True,

        )

    }


else:

    # ========================================================
    # LOCAL MYSQL
    # ========================================================

    DATABASES = {

        "default": {

            "ENGINE": "django.db.backends.mysql",

            "NAME": os.environ.get(
                "MYSQL_DATABASE",
                "ezgarden_db"
            ),

            "USER": os.environ.get(
                "MYSQL_USER",
                "root"
            ),

            "PASSWORD": os.environ.get(
                "MYSQL_PASSWORD",
                ""
            ),

            "HOST": os.environ.get(
                "MYSQL_HOST",
                "127.0.0.1"
            ),

            "PORT": os.environ.get(
                "MYSQL_PORT",
                "3306"
            ),

            "OPTIONS": {

                "charset": "utf8mb4",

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

TIME_ZONE = "Asia/Kuala_Lumpur"

USE_I18N = True

USE_TZ = True


# ============================================================
# STATIC FILES
# ============================================================

STATIC_URL = "/static/"

STATICFILES_DIRS = []

STATIC_ROOT = BASE_DIR / "staticfiles"


# ============================================================
# STATIC FILE STORAGE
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

SESSION_EXPIRE_AT_BROWSER_CLOSE = False

SESSION_COOKIE_AGE = (
    60 * 60 * 24 * 14
)

SESSION_SAVE_EVERY_REQUEST = True


# ============================================================
# COOKIE / HTTPS SETTINGS
# ============================================================

if IS_RENDER:

    SESSION_COOKIE_SECURE = True

    CSRF_COOKIE_SECURE = True

    SECURE_SSL_REDIRECT = True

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

# Django browser CSRF protection remains enabled.
# ESP32 API endpoints can continue using @csrf_exempt
# where required by your existing API implementation.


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

EMAIL_BACKEND = (
    "django.core.mail.backends.console.EmailBackend"
)


# ============================================================
# LOGGING
# ============================================================

LOGGING = {

    "version": 1,

    "disable_existing_loggers": False,

    "handlers": {

        "console": {

            "class": "logging.StreamHandler",

        },

    },

    "root": {

        "handlers": [
            "console"
        ],

        "level": "INFO",

    },

    "loggers": {

        "django": {

            "handlers": [
                "console"
            ],

            "level": "INFO",

            "propagate": False,

        },

    },

}
