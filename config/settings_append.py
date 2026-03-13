
# ==============================================
# 10. REST FRAMEWORK & API CONFIGURATION (AUTO-SWITCHING)
# ==============================================
# Import REST settings - these auto-switch between dev and production
from .rest_settings import REST_FRAMEWORK, SIMPLE_JWT

# Production CORS settings (only when not in local mode)
if not CORS_ALLOW_ALL_ORIGINS:
    # Add your production frontend URLs here
    CORS_ALLOWED_ORIGINS = [
        "https://corelink.et",
        "https://www.corelink.et",
        # Add Vercel/cPanel frontend URL when deployed:
        # "https://your-app.vercel.app",
    ]
    CORS_ALLOW_CREDENTIALS = True
    
    # Allow specific headers and methods for production
    CORS_ALLOW_HEADERS = [
        'authorization',
        'content-type',
        'x-requested-with',
        'accept',
        'origin',
        'x-csrftoken',
        'x-request-id',
    ]
    CORS_ALLOW_METHODS = ['GET', 'POST', 'PUT', 'PATCH', 'DELETE', 'OPTIONS']
