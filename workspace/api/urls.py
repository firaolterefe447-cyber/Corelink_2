"""
Workspace API URLs
"""
from django.urls import path
from . import views

urlpatterns = [
    # Team endpoints
    path('teams/', views.TeamListView.as_view(), name='team-list'),
    path('teams/my/', views.MyTeamsView.as_view(), name='my-teams'),
    path('teams/create/', views.TeamCreateView.as_view(), name='team-create'),
    path('teams/<slug:slug>/', views.TeamDetailView.as_view(), name='team-detail'),
    path('teams/<slug:slug>/update/', views.TeamUpdateView.as_view(), name='team-update'),
    path('teams/<slug:slug>/join/', views.JoinRequestCreateView.as_view(), name='team-join'),
    path('teams/<slug:slug>/requests/', views.TeamJoinRequestsView.as_view(), name='team-requests'),
    path('join-requests/<int:request_id>/<str:action>/', views.handle_join_request, name='handle-join-request'),
    path('my-join-requests/', views.MyJoinRequestsView.as_view(), name='my-join-requests'),
    
    # Chat endpoints
    path('teams/<slug:slug>/messages/', views.ChatMessageListView.as_view(), name='team-messages'),
    path('messages/mark-read/', views.mark_messages_read, name='mark-messages-read'),
    
    # Dashboard endpoints
    path('expert/dashboard/', views.expert_workspace_dashboard, name='expert-workspace-dashboard'),
    path('visionary/dashboard/', views.visionary_workspace_dashboard, name='visionary-workspace-dashboard'),
]
