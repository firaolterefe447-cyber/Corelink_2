from pathlib import Path
import os
import dj_database_url
from django.utils.translation import gettext_lazy as _

# Build paths inside the project
BASE_DIR = Path(__file__).resolve().parent.parent

# ==============================================
# 1. ENVIRONMENT DETECTION
# ==============================================
IS_RENDER = 'RENDER' in os.environ or 'onrender' in os.environ.get('RENDER_EXTERNAL_HOSTNAME', '')

print(f"\n✅ ENVIRONMENT: {'RENDER (Production)' if IS_RENDER else 'LOCAL (Development)'}")

# ==============================================
# 2. SECURITY
# ==============================================
SECRET_KEY = os.environ.get('SECRET_KEY', 'django-insecure-dev-key-change-me')

# DEBUG must be False on Render, but if things break, we can force it True temporarily
DEBUG = not IS_RENDER

ALLOWED_HOSTS = ["localhost", "127.0.0.1", "corelink-ethiopia.onrender.com"]
if IS_RENDER:
    hostname = os.environ.get('RENDER_EXTERNAL_HOSTNAME')
    if hostname:
        ALLOWED_HOSTS.append(hostname)

CSRF_TRUSTED_ORIGINS = ['https://corelink-ethiopia.onrender.com']

# ==============================================
# 3. APPLICATIONS
# ==============================================
INSTALLED_APPS = [
    "unfold",
    "unfold.contrib.filters",
    "unfold.contrib.forms",

    # CLOUDINARY (Must be at the TOP)
    "cloudinary_storage",
    "cloudinary",

    "django.contrib.admin",
    "django.contrib.auth",
    "django.contrib.contenttypes",
    "django.contrib.sessions",
    "django.contrib.messages",
    "django.contrib.staticfiles",

    # Third-Party Tools
    "tailwind",
    "theme",
    "django_browser_reload",
    "imagekit",
    "django_htmx",

    # CoreLink Project Apps
    "core",
    "accounts",
    "profiles",
    "workspace",
    "operations",
    "content",
]

MIDDLEWARE = [
    "django.middleware.security.SecurityMiddleware",
    "whitenoise.middleware.WhiteNoiseMiddleware",  # Handles Static Files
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

# ==============================================
# 4. DATABASE
# ==============================================
DATABASES = {
    'default': dj_database_url.config(
        default=f"sqlite:///{BASE_DIR / 'db.sqlite3'}",
        conn_max_age=600
    )
}

# ==============================================
# 5. AUTH & CONFIG
# ==============================================
AUTH_PASSWORD_VALIDATORS = []
AUTH_USER_MODEL = "accounts.CustomUser"
LANGUAGE_CODE = "en-us"
TIME_ZONE = "UTC"
USE_I18N = True
USE_TZ = True

# ==============================================
# 6. STATIC & MEDIA FILES (FIXED FOR 500 ERROR)
# ==============================================

# Cloudinary Keys
CLOUDINARY_STORAGE = {
    'CLOUD_NAME': 'dzue3kgvs',
    'API_KEY': '689947836155241',
    'API_SECRET': 'aGbVKQXU3B5po7V_B8AXsRM6WIc'
}

STATIC_URL = '/static/'
STATIC_ROOT = os.path.join(BASE_DIR, 'staticfiles')
MEDIA_URL = '/media/'
MEDIA_ROOT = BASE_DIR / 'media'

# Force directory creation
if not os.path.exists(STATIC_ROOT):
    os.makedirs(STATIC_ROOT)

TAILWIND_STATIC_DIR = os.path.join(BASE_DIR, 'theme/static')
if os.path.exists(TAILWIND_STATIC_DIR):
    STATICFILES_DIRS = [TAILWIND_STATIC_DIR]
else:
    STATICFILES_DIRS = []

# --- STORAGE CONFIGURATION (THE FIX) ---
if IS_RENDER:
    # PRODUCTION
    STORAGES = {
        "default": {
            "BACKEND": "cloudinary_storage.storage.MediaCloudinaryStorage",
        },
        "staticfiles": {
            "BACKEND": "whitenoise.storage.CompressedStaticFilesStorage",
        },
    }

    # [CRITICAL FIX]
    # django-cloudinary-storage crashes if these legacy variables are missing.
    # We map them to the new STORAGES values so the library finds what it needs.
    STATICFILES_STORAGE = STORAGES["staticfiles"]["BACKEND"]
    DEFAULT_FILE_STORAGE = STORAGES["default"]["BACKEND"]

else:
    # LOCAL
    STORAGES = {
        "default": {
            "BACKEND": "django.core.files.storage.FileSystemStorage",
        },
        "staticfiles": {
            "BACKEND": "django.contrib.staticfiles.storage.StaticFilesStorage",
        },
    }
    # Local fallback
    STATICFILES_STORAGE = STORAGES["staticfiles"]["BACKEND"]
    DEFAULT_FILE_STORAGE = STORAGES["default"]["BACKEND"]

# ==============================================
# 7. UNFOLD ADMIN THEME
# ==============================================
TAILWIND_APP_NAME = 'theme'
NPM_BIN_PATH = None if IS_RENDER else r"C:\Program Files\nodejs\npm.cmd"

UNFOLD = {
    "SITE_TITLE": "CoreLink Nexus",
    "SITE_HEADER": "GOD MODE",
    "SITE_URL": "/",
    "SIDEBAR": {
        "show_search": True,
        "show_all_applications": True,
        "navigation": [
            {
                "title": _("Operations Command"),
                "separator": True,
                "items": [
                    {"title": _("Expert Pool"), "icon": "engineering", "link": "/ops/pool/EXPERT/",
                     "badge": "verified"},
                    {"title": _("Visionary Pool"), "icon": "auto_awesome", "link": "/ops/pool/VISIONARY/",
                     "badge": "top tier"},
                    {"title": _("Founder Pool"), "icon": "rocket_launch", "link": "/ops/pool/FOUNDER/"},
                ],
            },
            {
                "title": _("System Intelligence"),
                "separator": True,
                "items": [
                    {"title": _("Dashboard"), "icon": "dashboard", "link": "/admin/"},
                    {"title": _("Users & Access"), "icon": "verified_user", "link": "/admin/accounts/customuser/"},
                ],
            },
        ],
    },
}
LOGIN_URL = 'login'           # Points to path('login/', ...)
LOGIN_REDIRECT_URL = 'dashboard' # Where to go after logging in
LOGOUT_REDIRECT_URL = 'home'     # Where to go after logging out