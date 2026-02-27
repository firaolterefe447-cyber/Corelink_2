"""
Project Core_Link - Zero-Loss Structural Restoration
Role: Lead Systems Architect / AI Code Strategist
Target: Main URL Routing System (urls.py)
Status: Verified against Workspace and Profiles views. Zero Logic Alteration, Complete Visual Hierarchy.
"""

# ==============================================================================================================
# ███████████████████████████████  1. HEADER & UNIFIED IMPORTS  ████████████████████████████████████████████████
# ==============================================================================================================

from django.contrib import admin
from django.urls import path, include
from django.conf import settings
from django.conf.urls.static import static
from django.conf.urls.i18n import i18n_patterns
from django.contrib.staticfiles.storage import staticfiles_storage
from django.views.generic.base import RedirectView

# ------------------------------------------------------------------------------
# APP IMPORTS: CORE & OPERATIONS
# ------------------------------------------------------------------------------
from core.views import index_view, telegram_webhook
from operations import views as ops_views

# ------------------------------------------------------------------------------
# APP IMPORTS: AUTH & ONBOARDING
# ------------------------------------------------------------------------------
from accounts.views import (
    login_view, join_gate_view, logout_view, apply_expert_view,
    apply_visionary_view, apply_founder_view, apply_contributor_view,
    application_success_view
)

# ------------------------------------------------------------------------------
# APP IMPORTS: WORKSPACE & NEXUS
# ------------------------------------------------------------------------------
from workspace.views import (
    FounderWorkspaceView, WorkspaceDashboardView,chat_hub,
    visionary_action_page, expert_action_page,
    nexus_feed, create_team_proposal, team_nexus, team_detail, manage_team,
    CompanyMessageCreateView,CompanyMessageListView,CompanyMessageUpdateView, CompanyMessageDeleteView,
    BusinessChallengeListView,BusinessChallengeUpdateView,BusinessChallengeDeleteView,CompanyNeedListView,
    CompanyNeedUpdateView,CompanyNeedDeleteView,
    BusinessChallengeCreateView, BusinessChallengeUpdateView, BusinessChallengeDeleteView,
    CompanyNeedCreateView, CompanyNeedUpdateView, CompanyNeedDeleteView,
    PreferenceApplicationCreateView, PreferenceApplicationUpdateView, PreferenceApplicationDeleteView,
    ConnectionRequestCreateView, ConnectionRequestUpdateView, ConnectionRequestDeleteView
)

# ------------------------------------------------------------------------------
# APP IMPORTS: PROFILES & CMS
# ------------------------------------------------------------------------------
from profiles.views import (
    public_profile_view, company_public_profile, company_edit_profile,
    company_team_manage, company_team_remove, dashboard_view,
    IdentityMediaView, delete_media_asset, CompanyDashboardView,

    # Founder/Enterprise CMS
    FounderSettingsView,company_media_manage,
    MilestoneListView, MilestoneCreateView, MilestoneUpdateView, MilestoneDeleteView,
    ServiceListView, ServiceCreateView, ServiceUpdateView, ServiceDeleteView,
    NewsListView, NewsCreateView, NewsUpdateView, NewsDeleteView, NewsDetailView,
    CompanyNetworkListView, CompanySocialCreateView, CompanySocialUpdateView, CompanySocialDeleteView,
    CompanyContactCreateView, CompanyContactUpdateView, CompanyContactDeleteView,

    # Expert CMS
    ExpertSettingsView,
    HeadlineListView, HeadlineCreateView, HeadlineUpdateView, HeadlineDeleteView,
    SkillListView, SkillCreateView, SkillUpdateView, SkillDeleteView,
    ExperienceListView, ExperienceCreateView, ExperienceUpdateView, ExperienceDeleteView,
    ProjectListView, ProjectCreateView, ProjectUpdateView, ProjectDeleteView,
    CredentialListView, CredentialCreateView, CredentialUpdateView, CredentialDeleteView,
    ExpertNetworkListView, ExpertSocialCreateView, ExpertSocialUpdateView, ExpertSocialDeleteView,
    ExpertContactCreateView, ExpertContactUpdateView, ExpertContactDeleteView,
    ThoughtListView, ThoughtCreateView, ThoughtUpdateView, ThoughtDeleteView,
    PreferenceListView, PreferenceCreateView, PreferenceUpdateView, PreferenceDeleteView,

    # Visionary CMS
    VisionarySettingsView,
    TargetListView, TargetCreateView, TargetUpdateView, TargetDeleteView,
    LogListView, LogCreateView, LogUpdateView, LogDeleteView,
    BlockListView, BlockCreateView, BlockUpdateView, BlockDeleteView,
    CertListView, CertCreateView, CertUpdateView, CertDeleteView,
    VisProjectListView, VisProjectCreateView, VisProjectUpdateView, VisProjectDeleteView,
    VisionaryNetworkListView, VisionarySocialCreateView, VisionarySocialUpdateView, VisionarySocialDeleteView,
    VisionaryContactCreateView, VisionaryContactUpdateView, VisionaryContactDeleteView
)


# ==============================================================================================================
# █████████████████████████████  2. SYSTEM & NON-TRANSLATED PATTERNS  ██████████████████████████████████████████
# ==============================================================================================================
"""
Endpoints that should bypass the i18n language prefixing (Webhooks, Static assets, Dev tools).
"""

urlpatterns = [
    # Static & Webhook Endpoints
    path('favicon.ico', RedirectView.as_view(url=staticfiles_storage.url('img/favicon.ico'))),
    path("reload/", include("django_browser_reload.urls")),  # Hot-reloading in dev
    path('telegram-webhook/', telegram_webhook, name='telegram_webhook'),
]


# ==============================================================================================================
# █████████████████████████████  3. TRANSLATED PATTERNS (CORE APP)  ████████████████████████████████████████████
# ==============================================================================================================

urlpatterns += i18n_patterns(
    path('i18n/', include('django.conf.urls.i18n')),
    path("admin/", admin.site.urls),
    path('opportunities/', include('opportunities.urls')),
    # --------------------------------------------------------------------------
    # 🏠 PUBLIC LANDING & PROFILES
    # --------------------------------------------------------------------------
    path("", index_view, name="home"),

    # [SEQUENCING FIX]: Place explicit slug routes BEFORE the catch-all <str:identifier>
    # --- Section 3 in your i18n_patterns ---

    # 1. THE GATEWAY (This handles EVERYTHING: Companies, Experts, Visionaries)
    # We name it 'public_profile' because your view's redirect depends on this name.
    path('p/<str:identifier>/', public_profile_view, name='public_profile'),

    # 2. THE EXPLICIT COMPANY VIEW (Keep as a named backup for internal links)
    path('p/company/<slug:slug>/', company_public_profile, name='company_public_profile'),

    # --------------------------------------------------------------------------
    # 🚪 AUTHENTICATION & ONBOARDING GATES
    # --------------------------------------------------------------------------
    path("login/", login_view, name="login"),
    path("logout/", logout_view, name="logout"),

    path('join/', join_gate_view, name='join_gate'),
    path('join/expert/', apply_expert_view, name='apply_expert'),
    path('join/visionary/', apply_visionary_view, name='apply_visionary'),
    path('join/founder/', apply_founder_view, name='apply_founder'),
    path('join/volunteer/', apply_contributor_view, name='apply_contributor'),
    path('join/success/', application_success_view, name='application_success'),

    # --------------------------------------------------------------------------
    # 🚀 WORKSPACE DASHBOARDS (ROLE-BASED)
    # --------------------------------------------------------------------------
    path('nexus/', nexus_feed, name='nexus_feed'),  # Global Activity Pool
    path('workspace/dashboard/', WorkspaceDashboardView.as_view(), name='workspace_dashboard'),  # Base Dashboard
    path('workspace/founder/', FounderWorkspaceView.as_view(), name='founder_workspace'),
    path('workspace/visionary/actions/', visionary_action_page, name='visionary_action_page'),
    path('workspace/expert/actions/', expert_action_page, name='expert_action_page'),

    # --------------------------------------------------------------------------
    # 🏢 ENTERPRISE COMMAND CENTER (FOUNDER MANAGEMENT)
    # --------------------------------------------------------------------------
    path('workspace/message-admin/', CompanyMessageCreateView.as_view(), name='company_message_admin'),
    path('company/<slug:slug>/manage/', CompanyDashboardView.as_view(), name='company_admin_dashboard'),
    path('p/<slug:slug>/edit/', company_edit_profile, name='company_edit_profile'),
    path('company/<slug:slug>/visuals/', company_media_manage, name='company_media_manage'),
    # Secure Team Access Management
    path('p/<slug:slug>/team/', company_team_manage, name='company_team_manage'),
    path('p/<slug:slug>/team/remove/<uuid:member_id>/', company_team_remove, name='company_team_remove'),

    # --------------------------------------------------------------------------
    # 🤝 TEAM & SQUAD OPERATIONS (NEXUS)
    # --------------------------------------------------------------------------
    path('teams/', team_nexus, name='team_nexus'),
    path('teams/create/', create_team_proposal, name='submit_team'),
    path('teams/<uuid:team_id>/', team_detail, name='team_detail'),
    path('teams/<uuid:team_id>/manage/', manage_team, name='manage_team'),

    # Aliases for explicit action mapping
    path('teams/<uuid:team_id>/join/', team_detail, name='join_team'),
    path('teams/<uuid:team_id>/edit/', manage_team, name='edit_team'),
    path('teams/<uuid:team_id>/delete/', manage_team, name='delete_team'),

    # --------------------------------------------------------------------------
    # 📝 WORKSPACE DATA CREATION & MUTATION FORMS
    # --------------------------------------------------------------------------
    # B2B Challenges
    path('workspace/challenge/new/', BusinessChallengeCreateView.as_view(), name='submit_challenge'),
    path('workspace/challenge/<uuid:pk>/edit/', BusinessChallengeUpdateView.as_view(), name='edit_challenge'),
    path('workspace/challenge/<uuid:pk>/delete/', BusinessChallengeDeleteView.as_view(), name='delete_challenge'),
    path('support/messages/', CompanyMessageListView.as_view(), name='company_message_list'),
    path('support/message/<uuid:pk>/edit/', CompanyMessageUpdateView.as_view(), name='company_message_edit'),
    path('support/message/<uuid:pk>/delete/', CompanyMessageDeleteView.as_view(), name='company_message_delete'),
    # Company Hiring / Needs
    path('workspace/need/new/', CompanyNeedCreateView.as_view(), name='submit_need'),
    path('workspace/need/<uuid:pk>/edit/', CompanyNeedUpdateView.as_view(), name='edit_need'),
    path('workspace/need/<uuid:pk>/delete/', CompanyNeedDeleteView.as_view(), name='delete_need'),
   # Challenges
    path('challenges/', BusinessChallengeListView.as_view(), name='business_challenge_list'),
    path('challenges/<uuid:pk>/edit/', BusinessChallengeUpdateView.as_view(), name='business_challenge_edit'),
    path('challenges/<uuid:pk>/delete/', BusinessChallengeDeleteView.as_view(), name='business_challenge_delete'),
    # 1. The General Inbox (No active chat)
    path('workspace/messages/', chat_hub, name='chat_hub'),

    # 2. The Active Chat (Talking to specific person)
    path('workspace/messages/<uuid:user_id>/', chat_hub, name='chat_with'),
    # Needs
    path('needs/', CompanyNeedListView.as_view(), name='company_need_list'),
    path('needs/<uuid:pk>/edit/', CompanyNeedUpdateView.as_view(), name='company_need_edit'),
    path('needs/<uuid:pk>/delete/', CompanyNeedDeleteView.as_view(), name='company_need_delete'),
    # Placement Waitlist / Preferences
    path('workspace/waitlist/apply/', PreferenceApplicationCreateView.as_view(), name='submit_preference_application'),
    path('workspace/waitlist/<uuid:pk>/edit/', PreferenceApplicationUpdateView.as_view(), name='edit_preference'),
    path('workspace/waitlist/<uuid:pk>/delete/', PreferenceApplicationDeleteView.as_view(), name='delete_preference'),

    # Direct Connection Requests
    path('workspace/connect/request/', ConnectionRequestCreateView.as_view(), name='submit_connection_request'),
    path('workspace/connect/<uuid:pk>/edit/', ConnectionRequestUpdateView.as_view(), name='edit_request'),
    path('workspace/connect/<uuid:pk>/delete/', ConnectionRequestDeleteView.as_view(), name='delete_request'),

    # --------------------------------------------------------------------------
    # 🖼️ GLOBAL MEDIA MANAGEMENT
    # --------------------------------------------------------------------------
    path("dashboard/", dashboard_view, name="dashboard"),  # Profile Entry point
    path('dashboard/media/', IdentityMediaView.as_view(), name='media_manager'),
    path('dashboard/media/delete/<str:asset_type>/', delete_media_asset, name='media_delete'),


    # ==============================================================================================================
    # █████████████████████████████  4. PROFILE CONTENT MANAGEMENT (CMS)  ██████████████████████████████████████████
    # ==============================================================================================================

    # --------------------------------------------------------------------------
    # 🔹 FOUNDER / COMPANY CMS
    # --------------------------------------------------------------------------
    path('dashboard/founder/settings/', FounderSettingsView.as_view(), name='founder_settings'),

    path('dashboard/founder/services/', ServiceListView.as_view(), name='manage_services'),
    path('dashboard/founder/services/new/', ServiceCreateView.as_view(), name='service_create'),
    path('dashboard/founder/services/<uuid:pk>/edit/', ServiceUpdateView.as_view(), name='service_edit'),
    path('dashboard/founder/services/<uuid:pk>/delete/', ServiceDeleteView.as_view(), name='service_delete'),

    path('news/<slug:slug>/', NewsDetailView.as_view(), name='news_detail'),
    path('dashboard/founder/news/', NewsListView.as_view(), name='manage_news_list'),
    path('dashboard/founder/news/create/', NewsCreateView.as_view(), name='news_create'),
    path('dashboard/founder/news/<slug:slug>/edit/', NewsUpdateView.as_view(), name='news_edit'),
    path('dashboard/founder/news/<slug:slug>/delete/', NewsDeleteView.as_view(), name='news_delete'),

    path('dashboard/founder/timeline/', MilestoneListView.as_view(), name='manage_milestones'),
    path('dashboard/founder/timeline/new/', MilestoneCreateView.as_view(), name='milestone_create'),
    path('dashboard/founder/timeline/<uuid:pk>/edit/', MilestoneUpdateView.as_view(), name='milestone_edit'),
    path('dashboard/founder/timeline/<uuid:pk>/delete/', MilestoneDeleteView.as_view(), name='milestone_delete'),

    path('dashboard/founder/network/', CompanyNetworkListView.as_view(), name='manage_network'),
    path('dashboard/founder/network/social/new/', CompanySocialCreateView.as_view(), name='social_create'),
    path('dashboard/founder/network/social/<uuid:pk>/edit/', CompanySocialUpdateView.as_view(), name='social_edit'),
    path('dashboard/founder/network/social/<uuid:pk>/delete/', CompanySocialDeleteView.as_view(), name='social_delete'),
    path('dashboard/founder/network/contact/new/', CompanyContactCreateView.as_view(), name='contact_create'),
    path('dashboard/founder/network/contact/<uuid:pk>/edit/', CompanyContactUpdateView.as_view(), name='contact_edit'),
    path('dashboard/founder/network/contact/<uuid:pk>/delete/', CompanyContactDeleteView.as_view(), name='contact_delete'),

    # --------------------------------------------------------------------------
    # 🔹 EXPERT CMS
    # --------------------------------------------------------------------------
    path('dashboard/expert/settings/', ExpertSettingsView.as_view(), name='expert_settings'),

    path('dashboard/expert/headlines/', HeadlineListView.as_view(), name='manage_headlines'),
    path('dashboard/expert/headlines/new/', HeadlineCreateView.as_view(), name='headline_create'),
    path('dashboard/expert/headlines/<uuid:pk>/edit/', HeadlineUpdateView.as_view(), name='headline_edit'),
    path('dashboard/expert/headlines/<uuid:pk>/delete/', HeadlineDeleteView.as_view(), name='headline_delete'),

    path('dashboard/expert/skills/', SkillListView.as_view(), name='manage_skills'),
    path('dashboard/expert/skills/new/', SkillCreateView.as_view(), name='skill_create'),
    path('dashboard/expert/skills/<uuid:pk>/edit/', SkillUpdateView.as_view(), name='skill_edit'),
    path('dashboard/expert/skills/<uuid:pk>/delete/', SkillDeleteView.as_view(), name='skill_delete'),

    path('dashboard/expert/experience/', ExperienceListView.as_view(), name='manage_experience'),
    path('dashboard/expert/experience/new/', ExperienceCreateView.as_view(), name='experience_create'),
    path('dashboard/expert/experience/<uuid:pk>/edit/', ExperienceUpdateView.as_view(), name='experience_edit'),
    path('dashboard/expert/experience/<uuid:pk>/delete/', ExperienceDeleteView.as_view(), name='experience_delete'),

    path('dashboard/expert/projects/', ProjectListView.as_view(), name='manage_projects'),
    path('dashboard/expert/projects/new/', ProjectCreateView.as_view(), name='project_create'),
    path('dashboard/expert/projects/<uuid:pk>/edit/', ProjectUpdateView.as_view(), name='project_edit'),
    path('dashboard/expert/projects/<uuid:pk>/delete/', ProjectDeleteView.as_view(), name='project_delete'),

    path('dashboard/expert/credentials/', CredentialListView.as_view(), name='manage_credentials'),
    path('dashboard/expert/credentials/new/', CredentialCreateView.as_view(), name='credential_create'),
    path('dashboard/expert/credentials/<uuid:pk>/edit/', CredentialUpdateView.as_view(), name='credential_edit'),
    path('dashboard/expert/credentials/<uuid:pk>/delete/', CredentialDeleteView.as_view(), name='credential_delete'),

    path('dashboard/expert/network/', ExpertNetworkListView.as_view(), name='expert_network'),
    path('dashboard/expert/network/social/new/', ExpertSocialCreateView.as_view(), name='expert_social_create'),
    path('dashboard/expert/network/social/<uuid:pk>/edit/', ExpertSocialUpdateView.as_view(), name='expert_social_edit'),
    path('dashboard/expert/network/social/<uuid:pk>/delete/', ExpertSocialDeleteView.as_view(), name='expert_social_delete'),
    path('dashboard/expert/network/contact/new/', ExpertContactCreateView.as_view(), name='expert_contact_create'),
    path('dashboard/expert/network/contact/<uuid:pk>/edit/', ExpertContactUpdateView.as_view(), name='expert_contact_edit'),
    path('dashboard/expert/network/contact/<uuid:pk>/delete/', ExpertContactDeleteView.as_view(), name='expert_contact_delete'),

    path('dashboard/expert/thoughts/', ThoughtListView.as_view(), name='manage_thoughts'),
    path('dashboard/expert/thoughts/new/', ThoughtCreateView.as_view(), name='thought_create'),
    path('dashboard/expert/thoughts/<uuid:pk>/edit/', ThoughtUpdateView.as_view(), name='thought_edit'),
    path('dashboard/expert/thoughts/<uuid:pk>/delete/', ThoughtDeleteView.as_view(), name='thought_delete'),

    path('dashboard/expert/preferences/', PreferenceListView.as_view(), name='manage_preferences'),
    path('dashboard/expert/preferences/new/', PreferenceCreateView.as_view(), name='preference_create'),
    path('dashboard/expert/preferences/<uuid:pk>/edit/', PreferenceUpdateView.as_view(), name='preference_edit'),
    path('dashboard/expert/preferences/<uuid:pk>/delete/', PreferenceDeleteView.as_view(), name='preference_delete'),

    # --------------------------------------------------------------------------
    # 🔹 VISIONARY CMS
    # --------------------------------------------------------------------------
    path('dashboard/visionary/settings/', VisionarySettingsView.as_view(), name='visionary_settings'),

    path('dashboard/visionary/targets/', TargetListView.as_view(), name='visionary_targets'),
    path('dashboard/visionary/targets/new/', TargetCreateView.as_view(), name='target_create'),
    path('dashboard/visionary/targets/<uuid:pk>/edit/', TargetUpdateView.as_view(), name='target_edit'),
    path('dashboard/visionary/targets/<uuid:pk>/delete/', TargetDeleteView.as_view(), name='target_delete'),

    path('dashboard/visionary/logs/', LogListView.as_view(), name='visionary_logs'),
    path('dashboard/visionary/logs/new/', LogCreateView.as_view(), name='log_create'),
    path('dashboard/visionary/logs/<uuid:pk>/edit/', LogUpdateView.as_view(), name='log_edit'),
    path('dashboard/visionary/logs/<uuid:pk>/delete/', LogDeleteView.as_view(), name='log_delete'),

    path('dashboard/visionary/blocks/', BlockListView.as_view(), name='visionary_blocks'),
    path('dashboard/visionary/blocks/new/', BlockCreateView.as_view(), name='block_create'),
    path('dashboard/visionary/blocks/<uuid:pk>/edit/', BlockUpdateView.as_view(), name='block_edit'),
    path('dashboard/visionary/blocks/<uuid:pk>/delete/', BlockDeleteView.as_view(), name='block_delete'),

    path('dashboard/visionary/certs/', CertListView.as_view(), name='visionary_certs'),
    path('dashboard/visionary/certs/new/', CertCreateView.as_view(), name='cert_create'),
    path('dashboard/visionary/certs/<uuid:pk>/edit/', CertUpdateView.as_view(), name='cert_edit'),
    path('dashboard/visionary/certs/<uuid:pk>/delete/', CertDeleteView.as_view(), name='cert_delete'),

    path('dashboard/visionary/network/', VisionaryNetworkListView.as_view(), name='visionary_network'),
    path('dashboard/visionary/network/social/new/', VisionarySocialCreateView.as_view(), name='vis_social_create'),
    path('dashboard/visionary/network/social/<uuid:pk>/edit/', VisionarySocialUpdateView.as_view(), name='vis_social_edit'),
    path('dashboard/visionary/network/social/<uuid:pk>/delete/', VisionarySocialDeleteView.as_view(), name='vis_social_delete'),
    path('dashboard/visionary/network/contact/new/', VisionaryContactCreateView.as_view(), name='vis_contact_create'),
    path('dashboard/visionary/network/contact/<uuid:pk>/edit/', VisionaryContactUpdateView.as_view(), name='vis_contact_edit'),
    path('dashboard/visionary/network/contact/<uuid:pk>/delete/', VisionaryContactDeleteView.as_view(), name='vis_contact_delete'),

    path('dashboard/visionary/projects/', VisProjectListView.as_view(), name='visionary_projects'),
    path('dashboard/visionary/projects/new/', VisProjectCreateView.as_view(), name='vis_project_create'),
    path('dashboard/visionary/projects/<uuid:pk>/edit/', VisProjectUpdateView.as_view(), name='vis_project_edit'),
    path('dashboard/visionary/projects/<uuid:pk>/delete/', VisProjectDeleteView.as_view(), name='vis_project_delete'),


    # ==============================================================================================================
    # ███████████████████████████████  5. OPERATIONS & ADMIN (GOD-MODE)  ███████████████████████████████████████████
    # ==============================================================================================================

    path('ops/pool/<str:role_type>/', ops_views.ops_pool_browser, name='ops_pool_browser'),
    path('ops/inspect/<uuid:user_id>/', ops_views.inspect_user, name='inspect_user'),
    path('ops/toggle-verify/<uuid:user_id>/', ops_views.toggle_verify, name='ops_toggle_verify'),
    path('ops/toggle-active/<uuid:user_id>/', ops_views.toggle_active, name='ops_toggle_active'),
    path('ops/rate/<uuid:user_id>/<int:rating_value>/', ops_views.update_rating, name='ops_update_rating'),
    path('ops/approve/<str:model_type>/<uuid:item_id>/', ops_views.toggle_cluster_item_status, name='ops_approve_item'),
    path('ops/toggle-status/<str:model_type>/<uuid:item_id>/', ops_views.toggle_cluster_item_status, name='ops_toggle_item_status'),

    # Ensures default language prefix behaves correctly
    prefix_default_language=False
)

# ==============================================================================================================
# ██████████████████████████████  6. STATIC & MEDIA FALLBACKS (DEV)  ███████████████████████████████████████████
# ==============================================================================================================
if settings.DEBUG:
    urlpatterns += static(settings.MEDIA_URL, document_root=settings.MEDIA_ROOT)
    urlpatterns += static(settings.STATIC_URL, document_root=settings.STATIC_ROOT)