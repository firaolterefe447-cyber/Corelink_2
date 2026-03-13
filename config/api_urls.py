"""
API URL Configuration
"""
from django.urls import path, include
from rest_framework_simplejwt.views import (
    TokenObtainPairView,
    TokenRefreshView,
    TokenVerifyView,
)

urlpatterns = [
    path('auth/token/', TokenObtainPairView.as_view(), name='token_obtain_pair'),
    path('auth/token/refresh/', TokenRefreshView.as_view(), name='token_refresh'),
    path('auth/token/verify/', TokenVerifyView.as_view(), name='token_verify'),
    path('accounts/', include('accounts.api.urls')),
    path('profiles/', include('profiles.api.urls')),
    path('workspace/', include('workspace.api.urls')),
    path('network/', include('network.api.urls')),
    path('opportunities/', include('opportunities.api.urls')),
]
