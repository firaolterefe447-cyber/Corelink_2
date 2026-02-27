"""
WSGI config for config project.

It exposes the WSGI callable as a module-level variable named ``application``.

For more information on this file, see
https://docs.djangoproject.com/en/5.0/howto/deployment/wsgi/
"""

import os
import django.conf.locale
from django.core.wsgi import get_wsgi_application

# 1. Define the Oromo language metadata
EXTRA_LANG_INFO = {
    'om': {
        'bidi': False,
        'code': 'om',
        'name': 'Oromo',
        'name_local': 'Afaan Oromoo',
    },
}

# 2. Inject it into Django's global locale info BEFORE the application loads
django.conf.locale.LANG_INFO.update(EXTRA_LANG_INFO)

os.environ.setdefault("DJANGO_SETTINGS_MODULE", "config.settings")

application = get_wsgi_application()