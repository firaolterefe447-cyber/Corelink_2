from pathlib import Path
import os
import dj_database_url
from django.utils.translation import gettext_lazy as _
from django.templatetags.static import static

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

# Paths
STATIC_URL = '/static/'
STATIC_ROOT = os.path.join(BASE_DIR, 'staticfiles')
STATICFILES_DIRS = [os.path.join(BASE_DIR, 'theme/static')]
MEDIA_URL = '/media/'
MEDIA_ROOT = BASE_DIR / 'media'

# ==============================================
# 6. STATIC & MEDIA FILES (FIXED FOR DJANGO 6.0)
# ==============================================

# ... (keep your CLOUDINARY_STORAGE and path definitions as they are)

# STORAGE CONFIGURATION
if IS_RENDER:
    # PRODUCTION (Render)
    STORAGES = {
        "default": {
            "BACKEND": "cloudinary_storage.storage.MediaCloudinaryStorage",
        },
        "staticfiles": {
            "BACKEND": "whitenoise.storage.CompressedStaticFilesStorage",
        },
    }

    # 👇 ADD THESE TWO LINES TO FIX THE DJANGO 6.0 / CLOUDINARY BUG
    # This satisfies the library's internal check for old Django settings
    STATICFILES_STORAGE = "whitenoise.storage.CompressedStaticFilesStorage"
    DEFAULT_FILE_STORAGE = "cloudinary_storage.storage.MediaCloudinaryStorage"

else:
    # LOCAL (PC)
    STORAGES = {
        "default": {
            "BACKEND": "django.core.files.storage.FileSystemStorage",
        },
        "staticfiles": {
            "BACKEND": "django.contrib.staticfiles.storage.StaticFilesStorage",
        },
    }
# ==============================================
# 7. UNFOLD ADMIN THEME
# ==============================================
TAILWIND_APP_NAME = 'theme'
NPM_BIN_PATH = None if IS_RENDER else r"C:\Program Files\nodejs\npm.cmd"

# settings.py

# settings.py

UNFOLD = {
    "DASHBOARD_CALLBACK": "core.dashboard.dashboard_callback",
    "SITE_TITLE": "CoreLink Nexus",
    "SITE_HEADER": "CORE.LINK",
    "SITE_URL": "/",
    # SITE_ICON is removed so it shows text only (Fixes broken image)

    # 1. THEME COLORS (Nexus Teal Palette)
    "COLORS": {
        "primary": {
            "50": "236 253 245",
            "100": "209 250 229",
            "200": "167 243 208",
            "300": "110 231 183",
            "400": "52 211 153",
            "500": "16 185 129",
            "600": "5 150 105",
            "700": "4 120 87",
            "800": "6 95 70",
            "900": "6 78 59",
            "950": "2 44 34",
        },
    },

    # 2. SIDEBAR NAVIGATION
    "SIDEBAR": {
        "show_search": True,
        "show_all_applications": False,
        "navigation": [
            # --- SECTION 1: SYSTEM ADMIN (Database Edit Mode) ---
            {
                "title": _("Global Command"),
                "separator": True,
                "items": [
                    {"title": _("Dashboard"), "icon": "dashboard", "link": "/admin/"},
                    {"title": _("User Registry"), "icon": "group", "link": "/admin/accounts/customuser/"},
                ],
            },
            {
                "title": _("Talent Ecosystem"),
                "separator": True,
                "items": [
                    {"title": _("Expert Profiles"), "icon": "engineering", "link": "/admin/profiles/expertprofile/"},
                    {"title": _("Visionary Profiles"), "icon": "school", "link": "/admin/profiles/visionaryprofile/"},
                    {"title": _("Founder Profiles"), "icon": "business", "link": "/admin/profiles/founderprofile/"},
                ],
            },
            {
                "title": _("Inbound Streams"),
                "separator": True,
                "items": [
                    {"title": _("Applications"), "icon": "approval", "link": "/admin/accounts/applicationrequest/", "badge": "action"},
                    {"title": _("Volunteers"), "icon": "volunteer_activism", "link": "/admin/accounts/communitycontributor/"},
                ],
            },

            # --- SECTION 2: SPECIAL BROWSERS (Your Custom Views) ---
            {
                "title": _("Live Operations View"),
                "separator": True,
                "collapsible": True,
                "items": [
                    {
                        "title": _("Browse Expert Pool"),
                        "icon": "manage_search",
                        "link": "/ops/pool/EXPERT/",
                        "badge": "View Mode"
                    },
                    {
                        "title": _("Browse Visionary Pool"),
                        "icon": "manage_search",
                        "link": "/ops/pool/VISIONARY/",
                    },
                    {
                        "title": _("Browse Founder Pool"),
                        "icon": "manage_search",
                        "link": "/ops/pool/FOUNDER/",
                    },
                ],
            },
        ],
    },

    # 3. TABS CONFIGURATION
    "TABS": [
        {
            "models": ["accounts.customuser"],
            "items": [
                {"title": _("Identity & Role"), "link": "#identity"},
                {"title": _("Security & Access"), "link": "#security"},
                {"title": _("Associations"), "link": "#associations"},
            ],
        },
        {
            "models": ["profiles.expertprofile"],
            "items": [
                {"title": _("Profile Overview"), "link": "#overview"},
                {"title": _("Professional Details"), "link": "#details"},
                {"title": _("Vetting & Skills"), "link": "#vetting"},
            ],
        },
    ],
}
LOGIN_URL = 'login'           # Points to path('login/', ...)
LOGIN_REDIRECT_URL = 'dashboard' # Where to go after logging in
LOGOUT_REDIRECT_URL = 'home'     # Where to go after logging out