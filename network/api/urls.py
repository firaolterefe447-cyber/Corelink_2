"""
Network API URLs
"""
from django.urls import path
from . import views

urlpatterns = [
    path('posts/', views.NetworkPostListView.as_view(), name='network-posts'),
    path('my-posts/', views.MyNetworkPostsView.as_view(), name='my-network-posts'),
    path('my-posts/<int:pk>/', views.NetworkPostDetailView.as_view(), name='network-post-detail'),
    path('search/', views.nexus_search, name='nexus-search'),
    path('profile/<str:username>/', views.get_user_profile_by_username, name='public-profile-by-username'),
]
