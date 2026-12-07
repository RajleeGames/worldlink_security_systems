from pathlib import Path

from decouple import Csv, config
from django.core.exceptions import ImproperlyConfigured


# =========================================================
# BASE DIRECTORY
# =========================================================

BASE_DIR = Path(__file__).resolve().parent.parent


# =========================================================
# CORE DJANGO SETTINGS
# =========================================================

SECRET_KEY = config(
    "DJANGO_SECRET_KEY",
    default="django-insecure-development-only-change-me",
)

DEBUG = config(
    "DJANGO_DEBUG",
    default=True,
    cast=bool,
)

ALLOWED_HOSTS = config(
    "DJANGO_ALLOWED_HOSTS",
    default="127.0.0.1,localhost",
    cast=Csv(),
)

CSRF_TRUSTED_ORIGINS = config(
    "DJANGO_CSRF_TRUSTED_ORIGINS",
    default=(
        "http://127.0.0.1:8000,"
        "http://localhost:8000"
    ),
    cast=Csv(),
)

APPEND_SLASH = True


# =========================================================
# APPLICATIONS
# =========================================================

INSTALLED_APPS = [
    "django.contrib.admin",
    "django.contrib.auth",
    "django.contrib.contenttypes",
    "django.contrib.sessions",
    "django.contrib.messages",
    "django.contrib.staticfiles",
    "django.contrib.humanize",
    "django.contrib.sitemaps",

    "core",
    "pages",
    "services",
    "projects",
    "products",
    "enquiries",
    "insights",
    "catalog",
    "visitor_analytics.apps.VisitorAnalyticsConfig",
    "quotations.apps.QuotationsConfig",
    "portal.apps.PortalConfig",
]


# =========================================================
# MIDDLEWARE
# =========================================================

MIDDLEWARE = [
    "django.middleware.security.SecurityMiddleware",
    "core.launch_middleware.PrivateResponseMiddleware",
    "django.contrib.sessions.middleware.SessionMiddleware",
    "django.middleware.locale.LocaleMiddleware",
    "core.website_language.WebsiteLanguageMiddleware",
    "django.middleware.common.CommonMiddleware",
    "visitor_analytics.middleware.VisitorAnalyticsMiddleware",
    "django.middleware.csrf.CsrfViewMiddleware",
    "django.contrib.auth.middleware.AuthenticationMiddleware",
    "django.contrib.messages.middleware.MessageMiddleware",
    "django.middleware.clickjacking.XFrameOptionsMiddleware",
]


# =========================================================
# URLS / WSGI / ASGI
# =========================================================

ROOT_URLCONF = "config.urls"

WSGI_APPLICATION = "config.wsgi.application"
ASGI_APPLICATION = "config.asgi.application"


# =========================================================
# TEMPLATES
# =========================================================

TEMPLATES = [
    {
        "BACKEND": (
            "django.template.backends.django."
            "DjangoTemplates"
        ),
        "DIRS": [
            BASE_DIR / "templates",
        ],
        "APP_DIRS": True,
        "OPTIONS": {
            "builtins": ["core.templatetags.wl_language"],
            "context_processors": [
                (
                    "django.template.context_processors."
                    "request"
                ),
                (
                    "django.contrib.auth."
                    "context_processors.auth"
                ),
                (
                    "django.contrib.messages."
                    "context_processors.messages"
                ),
                "core.context_processors.site_context",
                "core.seo_context.seo_context",
                "core.campaign_context.campaign_context",
                "core.website_language.language_context",
            ],
        },
    },
]


# =========================================================
# DATABASE
# =========================================================

DATABASE_ENGINE = config(
    "DATABASE_ENGINE",
    default="sqlite",
).strip().lower()

if DATABASE_ENGINE in {
    "postgres",
    "postgresql",
    "django.db.backends.postgresql",
}:
    DATABASES = {
        "default": {
            "ENGINE": "django.db.backends.postgresql",
            "NAME": config("DATABASE_NAME"),
            "USER": config("DATABASE_USER"),
            "PASSWORD": config("DATABASE_PASSWORD"),
            "HOST": config(
                "DATABASE_HOST",
                default="127.0.0.1",
            ),
            "PORT": config(
                "DATABASE_PORT",
                default="5432",
            ),
            "CONN_MAX_AGE": config(
                "DATABASE_CONN_MAX_AGE",
                default=60,
                cast=int,
            ),
            "OPTIONS": {
                "connect_timeout": config(
                    "DATABASE_CONNECT_TIMEOUT",
                    default=10,
                    cast=int,
                ),
            },
        }
    }
else:
    DATABASES = {
        "default": {
            "ENGINE": "django.db.backends.sqlite3",
            "NAME": BASE_DIR / "db.sqlite3",
            "OPTIONS": {
                "timeout": config(
                    "SQLITE_TIMEOUT",
                    default=30,
                    cast=int,
                ),
            },
        }
    }


# =========================================================
# PASSWORD VALIDATION
# =========================================================

AUTH_PASSWORD_VALIDATORS = [
    {
        "NAME": (
            "django.contrib.auth.password_validation."
            "UserAttributeSimilarityValidator"
        )
    },
    {
        "NAME": (
            "django.contrib.auth.password_validation."
            "MinimumLengthValidator"
        )
    },
    {
        "NAME": (
            "django.contrib.auth.password_validation."
            "CommonPasswordValidator"
        )
    },
    {
        "NAME": (
            "django.contrib.auth.password_validation."
            "NumericPasswordValidator"
        )
    },
]


# =========================================================
# INTERNATIONALISATION
# =========================================================

LANGUAGE_CODE = "en"
LANGUAGES = [("en", "English"), ("sw", "Kiswahili")]
# Enable only after reviewing all public Kiswahili copy and metadata.
WORLDLINK_SWAHILI_INDEXABLE = config("WORLDLINK_SWAHILI_INDEXABLE", default=False, cast=bool)
TIME_ZONE = "Africa/Dar_es_Salaam"

USE_I18N = True
USE_TZ = True


# =========================================================
# STATIC FILES
# =========================================================

STATIC_URL = "/static/"

STATICFILES_DIRS = [
    BASE_DIR / "static",
]

STATIC_ROOT = BASE_DIR / "staticfiles"

# Public static files must be readable/traversable by Nginx.
# This is deliberately configured on the staticfiles storage itself,
# instead of weakening private/media upload permissions.
STATIC_FILE_PERMISSIONS = 0o644
STATIC_DIRECTORY_PERMISSIONS = 0o755

STORAGES = {
    "default": {
        "BACKEND": (
            "django.core.files.storage."
            "FileSystemStorage"
        ),
    },
    "staticfiles": {
        "BACKEND": (
            "django.contrib.staticfiles.storage."
            "StaticFilesStorage"
        ),
        "OPTIONS": {
            "file_permissions_mode": STATIC_FILE_PERMISSIONS,
            "directory_permissions_mode": (
                STATIC_DIRECTORY_PERMISSIONS
            ),
        },
    },
}

if not DEBUG:
    STORAGES["staticfiles"] = {
        "BACKEND": (
            "django.contrib.staticfiles.storage."
            "ManifestStaticFilesStorage"
        ),
        "OPTIONS": {
            "file_permissions_mode": STATIC_FILE_PERMISSIONS,
            "directory_permissions_mode": (
                STATIC_DIRECTORY_PERMISSIONS
            ),
        },
    }


# =========================================================
# MEDIA FILES
# =========================================================

MEDIA_URL = "/media/"
MEDIA_ROOT = BASE_DIR / "media"

# Keep uploaded/media files on the existing restrictive permissions.
# The staticfiles storage above has its own public 0644/0755 modes.
FILE_UPLOAD_PERMISSIONS = 0o640
FILE_UPLOAD_DIRECTORY_PERMISSIONS = 0o750

DATA_UPLOAD_MAX_MEMORY_SIZE = config(
    "DATA_UPLOAD_MAX_MEMORY_SIZE",
    default=10 * 1024 * 1024,
    cast=int,
)

FILE_UPLOAD_MAX_MEMORY_SIZE = config(
    "FILE_UPLOAD_MAX_MEMORY_SIZE",
    default=5 * 1024 * 1024,
    cast=int,
)


# =========================================================
# DEFAULT PRIMARY KEY
# =========================================================

DEFAULT_AUTO_FIELD = "django.db.models.BigAutoField"


# =========================================================
# PUBLIC WEBSITE URL
# =========================================================

SITE_BASE_URL = config(
    "SITE_BASE_URL",
    default="http://127.0.0.1:8000",
).rstrip("/")


# =========================================================
# EMAIL — STANDARD DJANGO SMTP + ZOHO SSL
# =========================================================

EMAIL_BACKEND = (
    "django.core.mail.backends.smtp.EmailBackend"
)

EMAIL_HOST = config(
    "EMAIL_HOST",
    default="smtp.zoho.com",
)

EMAIL_PORT = config(
    "EMAIL_PORT",
    default=465,
    cast=int,
)

EMAIL_USE_SSL = config(
    "EMAIL_USE_SSL",
    default=True,
    cast=bool,
)

EMAIL_USE_TLS = config(
    "EMAIL_USE_TLS",
    default=False,
    cast=bool,
)

if EMAIL_USE_TLS and EMAIL_USE_SSL:
    raise ImproperlyConfigured(
        "EMAIL_USE_TLS and EMAIL_USE_SSL cannot both be True."
    )

EMAIL_HOST_USER = config(
    "EMAIL_HOST_USER",
    default="info@worldlinksecurity.co.tz",
)

EMAIL_HOST_PASSWORD = config(
    "EMAIL_HOST_PASSWORD",
    default="",
)

EMAIL_TIMEOUT = config(
    "EMAIL_TIMEOUT",
    default=30,
    cast=int,
)

DEFAULT_FROM_EMAIL = config(
    "DEFAULT_FROM_EMAIL",
    default=(
        "WorldLink Security Systems "
        "<info@worldlinksecurity.co.tz>"
    ),
)

SERVER_EMAIL = config(
    "SERVER_EMAIL",
    default=EMAIL_HOST_USER,
)

WORLDLINK_PUBLIC_EMAIL = config(
    "WORLDLINK_PUBLIC_EMAIL",
    default=EMAIL_HOST_USER,
)

WORLDLINK_INQUIRY_EMAILS = [
    email.strip()
    for email in config(
        "WORLDLINK_INQUIRY_EMAILS",
        default=EMAIL_HOST_USER,
    ).split(",")
    if email.strip()
]


# =========================================================
# BEEM AFRICA SMS
# =========================================================

BEEM_API_KEY = config(
    "BEEM_API_KEY",
    default="",
)

BEEM_SECRET_KEY = config(
    "BEEM_SECRET_KEY",
    default="",
)

BEEM_SENDER_ID = config(
    "BEEM_SENDER_ID",
    default="WORLDLINK",
)

BEEM_API_URL_SEND = config(
    "BEEM_API_URL_SEND",
    default="https://apisms.beem.africa/v1/send",
)

BEEM_BALANCE_URL = config(
    "BEEM_BALANCE_URL",
    default=(
        "https://apisms.beem.africa/"
        "public/v1/vendors/balance"
    ),
)

BEEM_DLR_URL = config(
    "BEEM_DLR_URL",
    default=(
        "https://dlrapi.beem.africa/"
        "public/v1/delivery-reports"
    ),
)

BEEM_REQUEST_TIMEOUT = config(
    "BEEM_REQUEST_TIMEOUT",
    default=20,
    cast=int,
)

WORLDLINK_ALERT_PHONES = [
    phone.strip()
    for phone in config(
        "WORLDLINK_ALERT_PHONES",
        default="",
    ).split(",")
    if phone.strip()
]

WORLDLINK_SEND_CUSTOMER_SMS = config(
    "WORLDLINK_SEND_CUSTOMER_SMS",
    default=True,
    cast=bool,
)


# =========================================================
# STAFF PORTAL AUTHENTICATION
# =========================================================

LOGIN_URL = "portal:login"
LOGIN_REDIRECT_URL = "portal:dashboard"
LOGOUT_REDIRECT_URL = "portal:login"

SESSION_COOKIE_AGE = 60 * 60 * 8
SESSION_SAVE_EVERY_REQUEST = True
SESSION_EXPIRE_AT_BROWSER_CLOSE = True


# =========================================================
# SESSION / CSRF / BROWSER SECURITY
# =========================================================

X_FRAME_OPTIONS = "DENY"
SECURE_CONTENT_TYPE_NOSNIFF = True
SECURE_REFERRER_POLICY = "strict-origin-when-cross-origin"
SECURE_CROSS_ORIGIN_OPENER_POLICY = "same-origin"

SESSION_COOKIE_HTTPONLY = True
SESSION_COOKIE_SAMESITE = "Lax"

CSRF_COOKIE_HTTPONLY = False
CSRF_COOKIE_SAMESITE = "Lax"

SECURE_SSL_REDIRECT = config(
    "DJANGO_SECURE_SSL_REDIRECT",
    default=not DEBUG,
    cast=bool,
)

SESSION_COOKIE_SECURE = config(
    "DJANGO_SESSION_COOKIE_SECURE",
    default=not DEBUG,
    cast=bool,
)

CSRF_COOKIE_SECURE = config(
    "DJANGO_CSRF_COOKIE_SECURE",
    default=not DEBUG,
    cast=bool,
)

SECURE_HSTS_SECONDS = 0
SECURE_HSTS_INCLUDE_SUBDOMAINS = False
SECURE_HSTS_PRELOAD = False

if not DEBUG:
    SECURE_PROXY_SSL_HEADER = (
        "HTTP_X_FORWARDED_PROTO",
        "https",
    )

    USE_X_FORWARDED_HOST = True

    SECURE_HSTS_SECONDS = config(
        "DJANGO_SECURE_HSTS_SECONDS",
        default=3600,
        cast=int,
    )

    SECURE_HSTS_INCLUDE_SUBDOMAINS = config(
        "DJANGO_SECURE_HSTS_INCLUDE_SUBDOMAINS",
        default=False,
        cast=bool,
    )

    SECURE_HSTS_PRELOAD = config(
        "DJANGO_SECURE_HSTS_PRELOAD",
        default=False,
        cast=bool,
    )


# =========================================================
# SEO, SEARCH ENGINES AND ANALYTICS
# =========================================================

SEO_DEFAULT_TITLE = config(
    "SEO_DEFAULT_TITLE",
    default="WorldLink Security Systems",
)

SEO_DEFAULT_DESCRIPTION = config(
    "SEO_DEFAULT_DESCRIPTION",
    default=(
        "WorldLink Security Systems provides CCTV, "
        "access control, networking, software development, "
        "GPS tracking and security solutions in Moshi, "
        "Kilimanjaro and across Tanzania."
    ),
)

GOOGLE_SITE_VERIFICATION = config(
    "GOOGLE_SITE_VERIFICATION",
    default="",
)

GOOGLE_ANALYTICS_ID = config(
    "GOOGLE_ANALYTICS_ID",
    default="",
)

MICROSOFT_CLARITY_ID = config(
    "MICROSOFT_CLARITY_ID",
    default="",
)

# First-party visitor analytics is opt-in.
WORLDLINK_ANALYTICS_REQUIRE_CONSENT = config(
    "WORLDLINK_ANALYTICS_REQUIRE_CONSENT",
    default=True,
    cast=bool,
)

WORLDLINK_ANALYTICS_RETENTION_DAYS = config(
    "WORLDLINK_ANALYTICS_RETENTION_DAYS",
    default=90,
    cast=int,
)

WORLDLINK_COOKIE_CONSENT_DAYS = config(
    "WORLDLINK_COOKIE_CONSENT_DAYS",
    default=180,
    cast=int,
)

# These paths must never appear in the public visitor panel.
WORLDLINK_ANALYTICS_EXCLUDED_PREFIXES = (
    "/admin/",
    "/portal/",
    "/static/",
    "/media/",
    "/privacy/consent/",
    "/favicon.ico",
    "/robots.txt",
    "/sitemap",
    "/service-worker.js",
    "/manifest.json",
    "/offline/",
)

SEO_TWITTER_USERNAME = config(
    "SEO_TWITTER_USERNAME",
    default="",
)

SOCIAL_PROFILE_URLS = config(
    "SOCIAL_PROFILE_URLS",
    default="",
    cast=Csv(),
)


# =========================================================
# BUSINESS STRUCTURED DATA
# =========================================================

BUSINESS_NAME = config(
    "BUSINESS_NAME",
    default="WorldLink Security Systems",
)

BUSINESS_PHONE = config(
    "BUSINESS_PHONE",
    default="+255780850748",
)

BUSINESS_EMAIL = config(
    "BUSINESS_EMAIL",
    default="info@worldlinksecurity.co.tz",
)

BUSINESS_STREET_ADDRESS = config(
    "BUSINESS_STREET_ADDRESS",
    default="Liwali Street",
)

BUSINESS_LOCALITY = config(
    "BUSINESS_LOCALITY",
    default="Moshi",
)

BUSINESS_REGION = config(
    "BUSINESS_REGION",
    default="Kilimanjaro",
)

BUSINESS_POSTAL_CODE = config(
    "BUSINESS_POSTAL_CODE",
    default="",
)

BUSINESS_COUNTRY = config(
    "BUSINESS_COUNTRY",
    default="Tanzania",
)

BUSINESS_COUNTRY_CODE = config(
    "BUSINESS_COUNTRY_CODE",
    default="TZ",
)

BUSINESS_LATITUDE = config(
    "BUSINESS_LATITUDE",
    default="-3.3568",
)

BUSINESS_LONGITUDE = config(
    "BUSINESS_LONGITUDE",
    default="37.3378",
)

BUSINESS_PRICE_RANGE = config(
    "BUSINESS_PRICE_RANGE",
    default="$$",
)

BUSINESS_OPENING_HOURS = config(
    "BUSINESS_OPENING_HOURS",
    default="Mo-Sa 08:00-18:00",
)

BUSINESS_AREA_SERVED = config(
    "BUSINESS_AREA_SERVED",
    default="Moshi,Kilimanjaro,Tanzania",
    cast=Csv(),
)


# =========================================================
# PROGRESSIVE WEB APP
# =========================================================

PWA_ENABLED = config(
    "PWA_ENABLED",
    default=True,
    cast=bool,
)

PWA_CACHE_VERSION = config(
    "PWA_CACHE_VERSION",
    default="v1",
)


# =========================================================
# ADMIN CONTACTS
# =========================================================

ADMINS = [
    (
        "WorldLink Site Admin",
        EMAIL_HOST_USER,
    )
]

MANAGERS = ADMINS


# =========================================================
# LOGGING
# =========================================================

DJANGO_LOG_LEVEL = config(
    "DJANGO_LOG_LEVEL",
    default="INFO",
).upper()

LOGGING = {
    "version": 1,
    "disable_existing_loggers": False,

    "formatters": {
        "verbose": {
            "format": (
                "[{levelname}] "
                "{asctime} "
                "{name} "
                "{module} "
                "{message}"
            ),
            "style": "{",
        },
    },

    "handlers": {
        "console": {
            "class": "logging.StreamHandler",
            "formatter": "verbose",
        },
    },

    "root": {
        "handlers": [
            "console",
        ],
        "level": DJANGO_LOG_LEVEL,
    },

    "loggers": {
        "django": {
            "handlers": [
                "console",
            ],
            "level": DJANGO_LOG_LEVEL,
            "propagate": False,
        },

        "enquiries": {
            "handlers": [
                "console",
            ],
            "level": DJANGO_LOG_LEVEL,
            "propagate": False,
        },

        "portal": {
            "handlers": [
                "console",
            ],
            "level": DJANGO_LOG_LEVEL,
            "propagate": False,
        },

        "quotations": {
            "handlers": [
                "console",
            ],
            "level": DJANGO_LOG_LEVEL,
            "propagate": False,
        },

        "visitor_analytics": {
            "handlers": [
                "console",
            ],
            "level": DJANGO_LOG_LEVEL,
            "propagate": False,
        },
    },
}
