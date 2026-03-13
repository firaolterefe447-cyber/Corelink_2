"""
Accounts API URLs
"""
from django.urls import path
from . import views

urlpatterns = [
    path('me/', views.CurrentUserView.as_view(), name='current-user'),
    path('me/update/', views.UserUpdateView.as_view(), name='user-update'),
    path('social-links/', views.SocialLinkListCreateView.as_view(), name='social-links'),
    path('social-links/<int:pk>/', views.SocialLinkDetailView.as_view(), name='social-link-detail'),
    path('contact-methods/', views.ContactMethodListCreateView.as_view(), name='contact-methods'),
    path('toggle-privacy/', views.toggle_privacy, name='toggle-privacy'),
]
