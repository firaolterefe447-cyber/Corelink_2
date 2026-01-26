from pathlib import Path
import os
import dj_database_url
from django.utils.translation import gettext_lazy as _

# Build paths inside the project
BASE_DIR = Path(__file__).resolve().parent.parent

# ==============================================
# 1. ROBUST ENVIRONMENT DETECTION
# ==============================================
# We check multiple variables to be 100% sure we are on Render
IS_RENDER = False
if 'RENDER' in os.environ:
    IS_RENDER = True
elif 'RENDER_EXTERNAL_HOSTNAME' in os.environ:
    IS_RENDER = True
elif 'onrender.com' in os.environ.get('RENDER_EXTERNAL_HOSTNAME', ''):
    IS_RENDER = True

print(f"\n✅ ENVIRONMENT CHECK: IS_RENDER = {IS_RENDER}")
print(f"✅ DJANGO VERSION: 6.0+")

# ==============================================
# SECURITY & DEBUG
# ==============================================
SECRET_KEY = os.environ.get('SECRET_KEY', 'django-insecure-local-dev-key')

DEBUG = not IS_RENDER

ALLOWED_HOSTS = ["localhost", "127.0.0.1", "corelink-ethiopia.onrender.com"]

if IS_RENDER:
    RENDER_EXTERNAL_HOSTNAME = os.environ.get('RENDER_EXTERNAL_HOSTNAME')
    if RENDER_EXTERNAL_HOSTNAME:
        ALLOWED_HOSTS.append(RENDER_EXTERNAL_HOSTNAME)

CSRF_TRUSTED_ORIGINS = ['https://corelink-ethiopia.onrender.com']

# ==============================================
# APPLICATIONS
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
    "whitenoise.middleware.WhiteNoiseMiddleware",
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
# DATABASE
# ==============================================
DATABASES = {
    'default': dj_database_url.config(
        default=f"sqlite:///{BASE_DIR / 'db.sqlite3'}",
        conn_max_age=600
    )
}

# ==============================================
# AUTH & MODEL
# ==============================================
AUTH_PASSWORD_VALIDATORS = []
AUTH_USER_MODEL = "accounts.CustomUser"

LANGUAGE_CODE = "en-us"
TIME_ZONE = "UTC"
USE_I18N = True
USE_TZ = True

# ==============================================
# STATIC & MEDIA FILES (DJANGO 6.0 CONFIG)
# ==============================================

# 1. Cloudinary Keys
CLOUDINARY_STORAGE = {
    'CLOUD_NAME': 'dzue3kgvs',
    'API_KEY': '689947836155241',
    'API_SECRET': 'aGbVKQXU3B5po7V_B8AXsRM6WIc'
}

# 2. Paths
STATIC_URL = '/static/'
STATIC_ROOT = os.path.join(BASE_DIR, 'staticfiles')
STATICFILES_DIRS = [os.path.join(BASE_DIR, 'theme/static')]

MEDIA_URL = '/media/'
MEDIA_ROOT = BASE_DIR / 'media'

# 3. STORAGES (The Critical Fix)
if IS_RENDER:
    # --- PRODUCTION ---
    print("🚀 STORAGE MODE: CLOUDINARY (Production)")
    STORAGES = {
        "default": {
            "BACKEND": "cloudinary_storage.storage.MediaCloudinaryStorage",
        },
        "staticfiles": {
            "BACKEND": "whitenoise.storage.CompressedManifestStaticFilesStorage",
        },
    }
else:
    # --- LOCAL ---
    print("💻 STORAGE MODE: FILESYSTEM (Local)")
    STORAGES = {
        "default": {
            "BACKEND": "django.core.files.storage.FileSystemStorage",
        },
        "staticfiles": {
            "BACKEND": "django.contrib.staticfiles.storage.StaticFilesStorage",
        },
    }

# ==============================================
# UNFOLD ADMIN THEME
# ==============================================
TAILWIND_APP_NAME = 'theme'
NPM_BIN_PATH = None if IS_RENDER else r"C:\Program Files\nodejs\npm.cmd"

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