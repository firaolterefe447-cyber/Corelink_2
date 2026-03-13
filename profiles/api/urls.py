"""
Profiles API URLs
"""
from django.urls import path
from . import views

urlpatterns = [
    # Profile endpoints
    path('me/', views.get_my_profile, name='my-profile'),
    
    # Expert endpoints
    path('expert/dashboard/', views.ExpertDashboardView.as_view(), name='expert-dashboard'),
    path('expert/profile/', views.ExpertProfileView.as_view(), name='expert-profile'),
    path('expert/projects/', views.ExpertProjectListCreateView.as_view(), name='expert-projects'),
    path('expert/projects/<int:pk>/', views.ExpertProjectDetailView.as_view(), name='expert-project-detail'),
    path('expert/experiences/', views.ExpertExperienceListCreateView.as_view(), name='expert-experiences'),
    path('expert/preferences/', views.JobPreferenceListCreateView.as_view(), name='expert-preferences'),
    path('expert/preferences/<int:pk>/', views.JobPreferenceDetailView.as_view(), name='expert-preference-detail'),
    
    # Visionary endpoints
    path('visionary/dashboard/', views.VisionaryDashboardView.as_view(), name='visionary-dashboard'),
    path('visionary/profile/', views.VisionaryProfileView.as_view(), name='visionary-profile'),
    path('visionary/learning-targets/', views.LearningTargetListCreateView.as_view(), name='visionary-targets'),
    path('visionary/growth-logs/', views.GrowthLogListCreateView.as_view(), name='visionary-logs'),
    path('visionary/vision-blocks/', views.VisionBlockListCreateView.as_view(), name='visionary-blocks'),
    path('visionary/certifications/', views.CertificationListCreateView.as_view(), name='visionary-certifications'),
    
    # Founder endpoints
    path('founder/dashboard/', views.FounderDashboardView.as_view(), name='founder-dashboard'),
    path('founder/profile/', views.FounderProfileView.as_view(), name='founder-profile'),
    
    # Company endpoints
    path('companies/', views.CompanyListView.as_view(), name='company-list'),
    path('companies/<slug:slug>/', views.CompanyDetailView.as_view(), name='company-detail'),
    path('companies/<slug:slug>/admin/', views.CompanyAdminDashboardView.as_view(), name='company-admin'),
    path('companies/<slug:slug>/team/', views.CompanyTeamView.as_view(), name='company-team'),
    
    # Public profile endpoints
    path('public/expert/<str:username>/', views.PublicExpertProfileView.as_view(), name='public-expert'),
    path('public/visionary/<str:username>/', views.PublicVisionaryProfileView.as_view(), name='public-visionary'),
]
