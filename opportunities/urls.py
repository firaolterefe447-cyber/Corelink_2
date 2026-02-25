# opportunities/urls.py

from django.urls import path
from . import views

app_name = 'opportunities'

urlpatterns = [
    # WORKSPACE URLs (Creator Dashboard)
    path('workspace/', views.WorkspaceOpportunityListView.as_view(), name='workspace_list'),
    path('workspace/create/', views.OpportunityCreateView.as_view(), name='create'),
    # --- 1. WORKSPACE (Posting & Managing) ---
path('workspace/application/<uuid:application_id>/inspect/', views.inspect_applicant_profile, name='inspect_profile'),
    path('workspace/', views.WorkspaceOpportunityListView.as_view(), name='workspace_list'),
    path('workspace/create/', views.OpportunityCreateView.as_view(), name='create'),
path('workspace/job/<uuid:pk>/edit/', views.OpportunityUpdateView.as_view(), name='edit'),
    path('workspace/job/<uuid:pk>/delete/', views.OpportunityDeleteView.as_view(), name='delete'),
    # --- 2. PUBLIC FEED (Viewing & Applying) ---
    path('', views.OpportunityFeedView.as_view(), name='feed'),
    path('<uuid:pk>/', views.OpportunityDetailView.as_view(), name='detail'),
    path('workspace/job/<uuid:pk>/pipeline/', views.ApplicantBoardView.as_view(), name='applicant_board'),
    path('workspace/application/<uuid:application_id>/update/', views.update_application_status, name='update_status'),
    # --- 3. THE ACTION PORTAL ---
    # Notice this is a separate URL specifically for the POST action
    path('<uuid:pk>/link/', views.link_profile_action, name='link_profile'),
    # We will build the Public Feed (Phase 3) next:
    # path('', views.PublicOpportunityFeedView.as_view(), name='feed'),
    # path('<uuid:pk>/', views.OpportunityDetailView.as_view(), name='detail'),
]