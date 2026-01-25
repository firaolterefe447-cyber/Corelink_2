from pathlib import Path
import os
import dj_database_url
from django.utils.translation import gettext_lazy as _

# Build paths inside the project like this: BASE_DIR / 'subdir'.
BASE_DIR = Path(__file__).resolve().parent.parent

# ==============================================
# ENVIRONMENT DETECTION (Local vs Render)
# ==============================================
IS_RENDER = 'RENDER' in os.environ

# ==============================================
# SECURITY & DEBUG
# ==============================================
SECRET_KEY = os.environ.get('SECRET_KEY', 'django-insecure-local-dev-key')

# DEBUG is True locally (PC), False on Render (Production)
DEBUG = not IS_RENDER

ALLOWED_HOSTS = ["localhost", "127.0.0.1"]
if IS_RENDER:
    RENDER_EXTERNAL_HOSTNAME = os.environ.get('RENDER_EXTERNAL_HOSTNAME')
    if RENDER_EXTERNAL_HOSTNAME:
        ALLOWED_HOSTS.append(RENDER_EXTERNAL_HOSTNAME)

INTERNAL_IPS = ["127.0.0.1"]

# ==============================================
# APPLICATIONS
# ==============================================
INSTALLED_APPS = [
    "cloudinary_storage",
    "unfold",  # Admin Theme
    "unfold.contrib.filters",
'cloudinary',

    "django.contrib.admin",
    "django.contrib.auth",
    "django.contrib.contenttypes",
    "django.contrib.sessions",
    "django.contrib.messages",

    # Storage apps must come before staticfiles

    "django.contrib.staticfiles",


    # Third-Party Tools
    "tailwind",
    "theme",
    "django_browser_reload",
    "imagekit",
    "django_htmx",

    # Your Project Apps
    "core",
    "accounts",
    "profiles",
    "workspace",
    "operations",
    "content",
]

MIDDLEWARE = [
    "django.middleware.security.SecurityMiddleware",
    "whitenoise.middleware.WhiteNoiseMiddleware", # Added for Render Static Files (Favicon/Hero)
    "django.contrib.sessions.middleware.SessionMiddleware",
    "django.middleware.common.CommonMiddleware",
    "django.middleware.csrf.CsrfViewMiddleware",
    "django.contrib.auth.middleware.AuthenticationMiddleware",
    "django.contrib.messages.middleware.MessageMiddleware",
    "django.middleware.clickjacking.XFrameOptionsMiddleware",
    "django_htmx.middleware.HtmxMiddleware",
    "django_browser_reload.middleware.BrowserReloadMiddleware",
]

ROOT_URLCONF = "config.urls"

TEMPLATES = [
    {
        'BACKEND': 'django.template.backends.django.DjangoTemplates',
        'DIRS': [BASE_DIR / 'theme' / 'templates'],
        'APP_DIRS': True,
        'OPTIONS': {
            'context_processors': [
                'django.template.context_processors.debug',
                'django.template.context_processors.request',
                'django.contrib.auth.context_processors.auth',
                'django.contrib.messages.context_processors.messages',
            ],
        },
    },
]

WSGI_APPLICATION = "config.wsgi.application"

# ==============================================
# DATABASE (SQLite on PC, Postgres on Render)
# ==============================================
DATABASES = {
    'default': dj_database_url.config(
        default=f"sqlite:///{BASE_DIR / 'db.sqlite3'}",
        conn_max_age=600
    )
}

# ==============================================
# PASSWORD & AUTH
# ==============================================
AUTH_PASSWORD_VALIDATORS = []
AUTH_USER_MODEL = "accounts.CustomUser"

# ==============================================
# INTERNATIONALIZATION
# ==============================================
LANGUAGE_CODE = "en-us"
TIME_ZONE = "UTC"
USE_I18N = True
USE_TZ = True

# ==============================================
# STATIC & MEDIA FILES (Cloudinary Setup)
# ==============================================
STATIC_URL = 'static/'

STATIC_ROOT = os.path.join(BASE_DIR, 'staticfiles')

# This tells Django to look inside your 'theme' folder
STATICFILES_DIRS = [
    os.path.join(BASE_DIR, 'theme/static'),
]

BASE_DIR = Path(__file__).resolve().parent.parent




# Media Logic: Local for PC, Cloudinary for Render
if IS_RENDER:
    # Use WhiteNoise to serve CSS/JS/Favicon on Render
    STATICFILES_STORAGE = 'whitenoise.storage.CompressedManifestStaticFilesStorage'

    # Use Cloudinary for uploaded images (Profile pictures)
    DEFAULT_FILE_STORAGE = 'cloudinary_storage.storage.MediaCloudinaryStorage'

    CLOUDINARY_STORAGE = {
        'CLOUD_NAME': 'dzue3kgvs',
        'API_KEY': '689947836155241',
        'API_SECRET': 'aGbVKQXU3B5po7V_B8AXsRM6WIc'
    }
else:
    # On your computer, save images to the 'media' folder
    MEDIA_URL = '/media/'
    MEDIA_ROOT = BASE_DIR / 'media'

# ==============================================
# TAILWIND CONFIGURATION
# ==============================================
TAILWIND_APP_NAME = 'theme'
IS_RENDER = 'RENDER' in os.environ
if IS_RENDER:
    # On Render, we use the standalone binary we download in build.sh
    NPM_BIN_PATH = None
else:
    # On your Windows machine, use your actual Node path
    # Make sure this path is correct for your PC!
    NPM_BIN_PATH = r"C:\Program Files\nodejs\npm.cmd"
# ==============================================
# UNFOLD ADMIN CONFIGURATION
# ==============================================
UNFOLD = {
    "SITE_TITLE": "CoreLink Nexus",
    "SITE_HEADER": "GOD MODE",
    "SITE_URL": "/",
    "COLORS": {
        "primary": {
            "50": "238 242 255", "100": "224 231 255", "200": "199 210 254",
            "300": "165 180 252", "400": "129 140 248", "500": "99 102 241",
            "600": "79 70 229", "700": "67 56 202", "800": "55 48 163",
            "900": "49 46 129", "950": "30 27 75",
        },
    },
    "SIDEBAR": {
        "show_search": True,
        "show_all_applications": True,
        "navigation": [
            {
                "title": _("Operations Command"),
                "separator": True,
                "items": [
                    {"title": _("Expert Pool"), "icon": "engineering", "link": "/ops/pool/expert/", "badge": "verified"},
                    {"title": _("Visionary Pool"), "icon": "auto_awesome", "link": "/ops/pool/visionary/", "badge": "top tier"},
                    {"title": _("Founder Pool"), "icon": "rocket_launch", "link": "/ops/pool/founder/"},
                ],
            },
            {
                "title": _("System Intelligence"),
                "separator": True,
                "items": [
                    {"title": _("Dashboard"), "icon": "dashboard", "link": "/admin/"},
                    {"title": _("Users & Access"), "icon": "verified_user", "link": "/admin/accounts/customuser/"},
                    {"title": _("Groups & Perms"), "icon": "lock", "link": "/admin/auth/group/"},
                ],
            },
        ],
    },
}
WHITENOISE_MANIFEST_STRICT = False
DEFAULT_FILE_STORAGE = 'cloudinary_storage.storage.MediaCloudinaryStorage'