import os
import sys

# Add project directory to the sys.path
sys.path.insert(0, os.path.dirname(__file__))

# Set the settings module
os.environ['DJANGO_SETTINGS_MODULE'] = 'config.settings'

# Import the WSGI application
from config.wsgi import application