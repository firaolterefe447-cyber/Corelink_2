from pathlib import Path
import os
import dj_database_url
from django.utils.translation import gettext_lazy as _

# Build paths inside the project like this: BASE_DIR / 'subdir'.
BASE_DIR = Path(__file__).resolve().parent.parent

# ==============================================
# ENVIRONMENT & SECURITY
# ==============================================
IS_RENDER = 'RENDER' in os.environ
SECRET_KEY = os.environ.get('SECRET_KEY', 'django-insecure-local-dev-key')

# DEBUG: False on Render, True on PC
DEBUG = not IS_RENDER

ALLOWED_HOSTS = ["*"]  # Allow all hosts to prevent 400 Bad Request
CSRF_TRUSTED_ORIGINS = ['https://corelink-ethiopia.onrender.com']  # Fixes 500 Error on Login

# ==============================================
# APPLICATIONS
# ==============================================
INSTALLED_APPS = [
    # Admin Theme (Must be before django.contrib.admin)
    "unfold",
    "unfold.contrib.filters",
    "cloudinary_storage",
    "cloudinary",

    "django.contrib.admin",
    "django.contrib.auth",
    "django.contrib.contenttypes",
    "django.contrib.sessions",
    "django.contrib.messages",
    "django.contrib.staticfiles",

    # Third-Party
    "tailwind",
    "theme",
    "django_browser_reload",
    "imagekit",
    "django_htmx",

    # Your Apps
    "core",
    "accounts",
    "profiles",
    "workspace",
    "operations",
    "content",
]

MIDDLEWARE = [
    "django.middleware.security.SecurityMiddleware",
    "whitenoise.middleware.WhiteNoiseMiddleware",  # Serves the CSS/Images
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
# DATABASE
# ==============================================
DATABASES = {
    'default': dj_database_url.config(
        default=f"sqlite:///{BASE_DIR / 'db.sqlite3'}",
        conn_max_age=600
    )
}

# ==============================================
# PASSWORDS & USER
# ==============================================
AUTH_PASSWORD_VALIDATORS = []
AUTH_USER_MODEL = "accounts.CustomUser"

LANGUAGE_CODE = "en-us"
TIME_ZONE = "UTC"
USE_I18N = True
USE_TZ = True

# ==============================================
# STATIC FILES (THE FIX)
# ==============================================
STATIC_URL = 'static/'
STATIC_ROOT = os.path.join(BASE_DIR, 'staticfiles')

STATICFILES_DIRS = [
    os.path.join(BASE_DIR, 'theme/static'),
]

# --- CRITICAL FIX FOR RENDER ---
# We use CompressedStaticFilesStorage.
# The 'Manifest' version you were using CRASHES (500) if one image is missing.
# This version is safe and will load your Admin CSS even if an image is broken.
STATICFILES_STORAGE = 'whitenoise.storage.CompressedStaticFilesStorage'

# ==============================================
# MEDIA FILES
# ==============================================
CLOUDINARY_STORAGE = {
    'CLOUD_NAME': 'dzue3kgvs',
    'API_KEY': '689947836155241',
    'API_SECRET': 'aGbVKQXU3B5po7V_B8AXsRM6WIc'
}

if IS_RENDER:
    DEFAULT_FILE_STORAGE = 'cloudinary_storage.storage.MediaCloudinaryStorage'
else:
    MEDIA_URL = '/media/'
    MEDIA_ROOT = BASE_DIR / 'media'
    DEFAULT_FILE_STORAGE = 'django.core.files.storage.FileSystemStorage'

# ==============================================
# TAILWIND & ADMIN
# ==============================================
TAILWIND_APP_NAME = 'theme'
NPM_BIN_PATH = None if IS_RENDER else r"C:\Program Files\nodejs\npm.cmd"

UNFOLD = {
    "SITE_TITLE": "CoreLink Nexus",
    "SITE_HEADER": "GOD MODE",
    "SITE_URL": "/",
}