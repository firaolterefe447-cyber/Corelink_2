from django.urls import path
from . import views

urlpatterns = [
    # Dashboards
    path('workspace/dashboard/', views.WorkspaceDashboardView.as_view(), name='workspace_dashboard'),
    path('workspace/founder/', views.FounderWorkspaceView.as_view(), name='founder_workspace'),
    path('workspace/visionary/actions/', views.visionary_action_page, name='visionary_action_page'),
    path('workspace/expert/actions/', views.expert_action_page, name='expert_action_page'),

    # Message Admin & Support
    path('workspace/message-admin/', views.CompanyMessageCreateView.as_view(), name='company_message_admin'),
    path('support/messages/', views.CompanyMessageListView.as_view(), name='company_message_list'),
    path('support/message/<uuid:pk>/edit/', views.CompanyMessageUpdateView.as_view(), name='company_message_edit'),
    path('support/message/<uuid:pk>/delete/', views.CompanyMessageDeleteView.as_view(), name='company_message_delete'),

    # Teams / Nexus
    path('teams/', views.team_nexus, name='team_nexus'),
    path('teams/create/', views.create_team_proposal, name='submit_team'),
    path('team/<slug:slug>/', views.team_detail, name='team_detail'),
    # Change this line in your urls.py:
    path('teams/<slug:slug>/manage/', views.manage_team, name='manage_team'),
    path('teams/<uuid:team_id>/join/', views.team_detail, name='join_team'),
    path('team/<slug:slug>/edit/', views.create_team_proposal, name='edit_team'),
    path('team/<slug:slug>/delete/', views.manage_team, name='delete_team'),

    # Challenges
    path('workspace/challenge/new/', views.BusinessChallengeCreateView.as_view(), name='submit_challenge'),
    path('workspace/challenge/<uuid:pk>/edit/', views.BusinessChallengeUpdateView.as_view(), name='edit_challenge'),
    path('workspace/challenge/<uuid:pk>/delete/', views.BusinessChallengeDeleteView.as_view(), name='delete_challenge'),
    path('challenges/', views.BusinessChallengeListView.as_view(), name='business_challenge_list'),
    path('challenges/<uuid:pk>/edit/', views.BusinessChallengeUpdateView.as_view(), name='business_challenge_edit'),
    path('challenges/<uuid:pk>/delete/', views.BusinessChallengeDeleteView.as_view(), name='business_challenge_delete'),

    # Needs
    path('workspace/need/new/', views.CompanyNeedCreateView.as_view(), name='submit_need'),
    path('workspace/need/<uuid:pk>/edit/', views.CompanyNeedUpdateView.as_view(), name='edit_need'),
    path('workspace/need/<uuid:pk>/delete/', views.CompanyNeedDeleteView.as_view(), name='delete_need'),
    path('needs/', views.CompanyNeedListView.as_view(), name='company_need_list'),
    path('needs/<uuid:pk>/edit/', views.CompanyNeedUpdateView.as_view(), name='company_need_edit'),
    path('needs/<uuid:pk>/delete/', views.CompanyNeedDeleteView.as_view(), name='company_need_delete'),

    # Messaging Hub
    path('workspace/messages/', views.chat_hub, name='chat_hub'),
    path('workspace/messages/<uuid:user_id>/', views.chat_hub, name='chat_with'),
# Add this alongside your other chat URLs
path('chat/delete/<uuid:message_id>/', views.delete_message, name='delete_message'),
    # Waitlist / Preferences
    path('workspace/waitlist/apply/', views.PreferenceApplicationCreateView.as_view(),
         name='submit_preference_application'),
    path('workspace/waitlist/<uuid:pk>/edit/', views.PreferenceApplicationUpdateView.as_view(), name='edit_preference'),
    path('workspace/waitlist/<uuid:pk>/delete/', views.PreferenceApplicationDeleteView.as_view(),
         name='delete_preference'),

    # Direct Connection Requests
    path('workspace/connect/request/', views.ConnectionRequestCreateView.as_view(), name='submit_connection_request'),
    path('workspace/connect/<uuid:pk>/edit/', views.ConnectionRequestUpdateView.as_view(), name='edit_request'),
    path('workspace/connect/<uuid:pk>/delete/', views.ConnectionRequestDeleteView.as_view(), name='delete_request'),
]