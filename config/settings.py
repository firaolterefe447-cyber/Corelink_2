from pathlib import Path
import os
from django.utils.translation import gettext_lazy as _
import django.conf.locale
# ==============================================
# 0. BASE DIRECTORY SETUP
# ==============================================
# Resolves the absolute path to the project root
BASE_DIR = Path(__file__).resolve().parent.parent

# ==============================================
# 1. ENVIRONMENT DETECTION (CRITICAL)
# ==============================================
# We detect HahuCloud by checking if the 'corelink' system user directory exists.
# This allows the same file to work on your PC (Local) and the Server (Production).
IS_HAHU = os.path.exists('/home/corelink')

# ==============================================
# 2. SECURITY CONFIGURATION
# ==============================================
# In production, we fetch the secret key from environment variables for safety.
# Locally, it falls back to a development key.
SECRET_KEY = os.environ.get('SECRET_KEY', 'django-insecure-corelink-nexus-v1-development-only')

# DEBUG is automatically DISABLED on the server to prevent exposing code details.
DEBUG = not IS_HAHU

# Explicitly defining which domains/IPs can access this Django app.
ALLOWED_HOSTS = [
    "corelink.et",
    "www.corelink.et",
    "91.204.209.4",
    "localhost",
    "127.0.0.1"
]

# Security requirement for modern Django versions when using forms/admin over HTTPS
CSRF_TRUSTED_ORIGINS = [
    "https://corelink.et",
    "https://www.corelink.et"
]

# ==============================================
# 3. APPLICATION DEFINITIONS
# ==============================================
INSTALLED_APPS = [
    # Premium Admin Theme (Must be above django.contrib.admin)
    "unfold",
    "unfold.contrib.filters",
    "unfold.contrib.forms",

    # Core Django Apps
    "django.contrib.admin",
    "django.contrib.auth",
    "django.contrib.contenttypes",
    "django.contrib.sessions",
    "django.contrib.messages",
    "django.contrib.staticfiles",

    # Third-Party Optimization Tools
    "tailwind",
    "theme",
    "django_browser_reload",
    "imagekit",
    "django_htmx",

    # Custom Project Modules
    "core",
    "accounts",
    "profiles",
    "workspace",
    "operations",
    "content",
     "network",
     'watson',
     'opportunities'

]

MIDDLEWARE = [
    "django.middleware.security.SecurityMiddleware",
    # Whitenoise handles static file compression and caching for fast loading
    "whitenoise.middleware.WhiteNoiseMiddleware",
    "django.contrib.sessions.middleware.SessionMiddleware",
    'django.middleware.locale.LocaleMiddleware',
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
        'profiles.context_processors.company_access_context',
            ],
        },
    },
]

# ==============================================
# 4. DATABASE CONFIGURATION (POSTGRESQL)
# ==============================================
if IS_HAHU:
    # PRODUCTION: Using the PostgreSQL database created in cPanel
    DATABASES = {
        'default': {
            'ENGINE': 'django.db.backends.postgresql',
            'NAME': 'corelink_corelink_db',
            'USER': 'corelink_firaol',
            'PASSWORD': '7pzAT4PJ*ONCWQ,w',  # <--- INSERT YOUR GENERATED PASSWORD HERE
            'HOST': 'localhost',
            'PORT': '5432',
        }
    }
else:
    # LOCAL: Using SQLite for rapid development on your PC
    DATABASES = {
        'default': {
            'ENGINE': 'django.db.backends.sqlite3',
            'NAME': BASE_DIR / 'db.sqlite3',
        }
    }

# ==============================================
# 5. AUTHENTICATION & LOCALIZATION
# ==============================================
AUTH_PASSWORD_VALIDATORS = []  # Keeping simple for now; recommended to enable in final stage
AUTH_USER_MODEL = "accounts.CustomUser"

LANGUAGE_CODE = "en-us"
TIME_ZONE = "UTC"
USE_I18N = True
USE_TZ = True
# ==============================================
# 5. AUTHENTICATION & LOCALIZATION
# ==============================================
LANGUAGE_CODE = "en-us"
TIME_ZONE = "UTC"
USE_I18N = True
USE_TZ = True

LANGUAGES = [
    ('en', _('English')),
    ('am', _('Amharic')),
    ('om', _('Oromo')),
]


EXTRA_LANG_INFO = {
    'am': {
        'bidi': False, # Amharic is Left-to-Right
        'code': 'am',
        'name': 'Amharic',
        'name_local': 'አማርኛ',
    },
    'om': {
        'bidi': False, # Oromo is Left-to-Right
        'code': 'om',
        'name': 'Oromo',
        'name_local': 'Afaan Oromoo',
    },
}

# This step injects your custom languages into Django's core
import django.conf.locale
from django.conf import global_settings

# Merge your extra info into the global registry
django.conf.locale.LANG_INFO.update(EXTRA_LANG_INFO)


# 3. Create a folder path for translation files
LOCALE_PATHS = [
    os.path.join(BASE_DIR, 'locale'),
]
EXTRA_LANG_INFO = {
    'am': {
        'bidi': False, # Amharic is Left-to-Right
        'code': 'am',
        'name': 'Amharic',
        'name_local': 'አማርኛ',
    },
}
django.conf.locale.LANG_INFO.update(EXTRA_LANG_INFO)
# ==============================================
# 6. STATIC AND MEDIA ASSETS (HAHU NATIVE)
# ==============================================
# STATIC: For CSS, JS, and project-wide logos
STATIC_URL = '/static/'
STATICFILES_DIRS = [os.path.join(BASE_DIR, 'theme/static')]

# MEDIA: For user-uploaded images and dynamic hero banners
MEDIA_URL = '/media/'

if IS_HAHU:
    # On HahuCloud, assets must be in public_html to be accessible via the web
    STATIC_ROOT = '/home/corelink/public_html/static'
    MEDIA_ROOT = '/home/corelink/public_html/media'
else:
    # On your PC, assets are kept in the project folder
    STATIC_ROOT = os.path.join(BASE_DIR, 'staticfiles')
    MEDIA_ROOT = os.path.join(BASE_DIR, 'media')

# Efficient storage management for production
STORAGES = {
    "default": {
        "BACKEND": "django.core.files.storage.FileSystemStorage",
    },
    "staticfiles": {
        "BACKEND": "whitenoise.storage.CompressedStaticFilesStorage",
    },
}

# ==============================================
# 7. TAILWIND & ADMIN THEME CONFIGURATION
# ==============================================
TAILWIND_APP_NAME = 'theme'
# Automatically detects if Node.js is needed based on environment
NPM_BIN_PATH = None if IS_HAHU else r"C:\Program Files\nodejs\npm.cmd"

UNFOLD = {
    "DASHBOARD_CALLBACK": "core.dashboard.dashboard_callback",
    "SITE_TITLE": "CoreLink Nexus",
    "SITE_HEADER": "CORE.LINK",
    "SITE_URL": "/",

    # COLORS configuration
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
    "SIDEBAR": {
        "show_search": True,
        "show_all_applications": False,
        "navigation": [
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
                    {
                        "title": _("Expert Profiles"),
                        "icon": "engineering",
                        "link": "/admin/profiles/expertprofile/",
                        "permission": lambda request: request.user.is_superuser,
                    },
                    {
                        "title": _("Visionary Profiles"),
                        "icon": "school",
                        "link": "/admin/profiles/visionaryprofile/",
                        "permission": lambda request: request.user.is_superuser,
                    },
                    {
                        "title": _("Founder Profiles"),
                        "icon": "business",
                        "link": "/admin/profiles/founderprofile/",
                        "permission": lambda request: request.user.is_superuser,
                    },
                ],
            },
            {
                "title": _("Inbound Streams"),
                "separator": True,
                "items": [
                    {
                        "title": _("Applications"),
                        "icon": "approval",
                        "link": "/admin/accounts/applicationrequest/",
                        "badge": "action",
                        "permission": lambda request: request.user.is_superuser,
                    },
                    {
                        "title": _("Volunteers"),
                        "icon": "volunteer_activism",
                        "link": "/admin/accounts/communitycontributor/",
                        "permission": lambda request: request.user.is_superuser,
                    },
                ],
            },
            {
                "title": _("Live Operations View"),
                "separator": True,
                "collapsible": True,
                "items": [
                    {
                        "title": _("Browse Expert Pool"),
                        "icon": "manage_search",
                        "link": "/ops/pool/EXPERT/",
                        "badge": "View Mode",
                        "permission": lambda request: request.user.is_superuser,
                    },
                    {
                        "title": _("Browse Visionary Pool"),
                        "icon": "manage_search",
                        "link": "/ops/pool/VISIONARY/",
                        "permission": lambda request: request.user.is_superuser,
                    },
                    {
                        "title": _("Browse Founder Pool"),
                        "icon": "manage_search",
                        "link": "/ops/pool/FOUNDER/",
                        "permission": lambda request: request.user.is_superuser,
                    },
                ],
            },
            {
                "title": _("Security HQ"),
                "separator": True,
                "collapsible": True,
                "items": [
                    {
                        "title": _("Blackbox Ledger"),
                        "icon": "visibility",
                        "link": "/admin/operations/auditlog/",
                        "badge": "Top Secret",
                        "permission": lambda request: request.user.is_superuser,
                    },
                    {
                        "title": _("Staff Control"),
                        "icon": "admin_panel_settings",
                        "link": "/admin/accounts/customuser/?is_staff__exact=1",
                        "permission": lambda request: request.user.is_superuser,
                    },
                ],
            },
        ],
    },
    "TABS": [
        {
            "models": ["accounts.customuser"],
            "items": [
                {"title": _("Identity & Role"), "link": "#identity"},
                {"title": _("Security & Access"), "link": "#security"},
                {"title": _("Permissions"), "link": "#permissions"},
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
# ==============================================
# 8. ACCESS CONTROL REDIRECTS
# ==============================================
LOGIN_URL = 'login'
LOGIN_REDIRECT_URL = 'dashboard'
LOGOUT_REDIRECT_URL = 'home'
# settings.py
DEFAULT_AUTO_FIELD = 'django.db.models.BigAutoField'
# settings.py

# Paste the token you got from BotFather inside the quotes
TELEGRAM_BOT_TOKEN = '8233897962:AAFgzSfOQCj6RJAp3P4PT1j-AQRA1roFQJA'

# Your website address (We will fix this in Step 6, leave it blank for now)
TELEGRAM_WEBHOOK_URL = 'https://corelink.et/telegram-webhook/'