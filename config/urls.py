from django.contrib import admin
from django.urls import path, include
from django.conf import settings
from django.conf.urls.static import static
from django.conf.urls.i18n import i18n_patterns

# --- VIEW IMPORTS ---
from core.views import index_view, telegram_webhook
from content import views as content_views
from operations import views as ops_views

# --- WORKSPACE VIEWS ---
from workspace.views import (
    # Dashboards & Landing Pages
    FounderWorkspaceView,
    WorkspaceDashboardView,
    visionary_action_page,
    expert_action_page,
    # Update Views
    BusinessChallengeUpdateView, BusinessChallengeDeleteView,
    CompanyNeedUpdateView, CompanyNeedDeleteView,
    TeamUpdateView, TeamDeleteView,
    TeamMembershipUpdateView, TeamMembershipDeleteView,
    PreferenceApplicationUpdateView, PreferenceApplicationDeleteView,
    ConnectionRequestUpdateView, ConnectionRequestDeleteView,
    # Forms
    BusinessChallengeCreateView,
    CompanyNeedCreateView,
    TeamCreateView,
    TeamMembershipCreateView,
    PreferenceApplicationCreateView,
    ConnectionRequestCreateView
)

# --- PROFILE VIEW IMPORTS ---
from profiles.views import (
    # Core Profile Views
    public_profile_view,
    dashboard_view,
    FounderSettingsView,
    MilestoneListView, MilestoneCreateView, MilestoneUpdateView, MilestoneDeleteView,
    ServiceListView, ServiceCreateView, ServiceUpdateView, ServiceDeleteView,
    NewsListView, NewsCreateView, NewsUpdateView, NewsDeleteView, NewsDetailView,

    # Universal Engines (HTMX)
    get_dashboard_form,
    manage_entity_data,
    delete_entity_item,
    NetworkListView,
    SocialCreateView, SocialUpdateView, SocialDeleteView,
    ContactCreateView, ContactUpdateView, ContactDeleteView,

    # Profile Specifics (HTMX)
    update_avatar,
    update_cover,
    update_bio,
    edit_profile,
    update_status,
    update_cv,
# 4. EXPERT VIEWS (Full Page - NEW)
    # Phase 1: Identity
    ExpertSettingsView,
    HeadlineListView, HeadlineCreateView, HeadlineUpdateView, HeadlineDeleteView,
    # Phase 2: Resume Engine
    SkillListView, SkillCreateView, SkillUpdateView, SkillDeleteView,
    ExperienceListView, ExperienceCreateView, ExperienceUpdateView, ExperienceDeleteView,
    # Phase 3: Portfolio & Credentials
    ProjectListView, ProjectCreateView, ProjectUpdateView, ProjectDeleteView,
    CredentialListView, CredentialCreateView, CredentialUpdateView, CredentialDeleteView,
    # Phase 4: Network, Thoughts, Preferences
    ExpertNetworkListView,
    ExpertSocialCreateView, ExpertSocialUpdateView, ExpertSocialDeleteView,
    ExpertContactCreateView, ExpertContactUpdateView, ExpertContactDeleteView,
    ThoughtListView, ThoughtCreateView, ThoughtUpdateView, ThoughtDeleteView,
    PreferenceListView, PreferenceCreateView, PreferenceUpdateView, PreferenceDeleteView,
  ################VISIONARY
  VisionarySettingsView,VisionarySettingsView,
    TargetListView, TargetCreateView, TargetUpdateView, TargetDeleteView,
    LogListView, LogCreateView, LogUpdateView, LogDeleteView,
    BlockListView, BlockCreateView, BlockUpdateView, BlockDeleteView,
    CertListView, CertCreateView, CertUpdateView, CertDeleteView,
    VisProjectListView, VisProjectCreateView, VisProjectUpdateView, VisProjectDeleteView,
)

# --- ACCOUNTS VIEWS ---
from accounts.views import (
    login_view,
    join_gate_view,
    logout_view,
    apply_expert_view,
    apply_visionary_view,
    apply_founder_view,
    apply_contributor_view,
    application_success_view
)

# ====================================================
# 1. NON-TRANSLATED PATTERNS (System Tools)
# ====================================================
urlpatterns = [
    path("reload/", include("django_browser_reload.urls")),
    path('telegram-webhook/', telegram_webhook, name='telegram_webhook'),
]

# ====================================================
# 2. TRANSLATED PATTERNS (User Facing Content)
# ====================================================
urlpatterns += i18n_patterns(
    path('i18n/', include('django.conf.urls.i18n')),
    path("admin/", admin.site.urls),

    # --- Public Pages ---
    path("", index_view, name="home"),
    path('p/<str:identifier>/', public_profile_view, name='public_profile'),

    # --- NEW ONBOARDING ---
    path('join/', join_gate_view, name='join_gate'),
    path('join/expert/', apply_expert_view, name='apply_expert'),
    path('join/visionary/', apply_visionary_view, name='apply_visionary'),
    path('join/founder/', apply_founder_view, name='apply_founder'),
    path('join/volunteer/', apply_contributor_view, name='apply_contributor'),
    path('join/success/', application_success_view, name='application_success'),

    # --- Authentication ---
    path("login/", login_view, name="login"),
    path("logout/", logout_view, name="logout"),

    # ====================================================
    # WORKSPACE & REQUESTS (ROLE BASED)
    # ====================================================

    # --- DASHBOARDS ---
    path('workspace/founder/', FounderWorkspaceView.as_view(), name='founder_workspace'),
    path('workspace/dashboard/', WorkspaceDashboardView.as_view(), name='workspace_dashboard'),
    path('workspace/visionary/actions/', visionary_action_page, name='visionary_action_page'),
    path('workspace/expert/actions/', expert_action_page, name='expert_action_page'),

    # --- CREATION FORMS (Names Fixed to Match Dashboard) ---
    path('workspace/challenge/new/', BusinessChallengeCreateView.as_view(), name='submit_challenge'),
    path('workspace/need/new/', CompanyNeedCreateView.as_view(), name='submit_need'),
    path('workspace/team/new/', TeamCreateView.as_view(), name='submit_team'),
    path('workspace/team/<uuid:team_id>/join/', TeamMembershipCreateView.as_view(), name='join_team'),

    # FIXED: These names now match the Visionary Dashboard template calls
    path('workspace/waitlist/apply/', PreferenceApplicationCreateView.as_view(), name='submit_preference_application'),
    path('workspace/connect/request/', ConnectionRequestCreateView.as_view(), name='submit_connection_request'),

    # --- UPDATE & DELETE ROUTES ---

    # 1. Challenges
    path('workspace/challenge/<uuid:pk>/edit/', BusinessChallengeUpdateView.as_view(), name='edit_challenge'),
    path('workspace/challenge/<uuid:pk>/delete/', BusinessChallengeDeleteView.as_view(), name='delete_challenge'),

    # 2. Company Needs (Jobs)
    path('workspace/need/<uuid:pk>/edit/', CompanyNeedUpdateView.as_view(), name='edit_need'),
    path('workspace/need/<uuid:pk>/delete/', CompanyNeedDeleteView.as_view(), name='delete_need'),

    # 3. Teams
    path('workspace/team/<uuid:pk>/edit/', TeamUpdateView.as_view(), name='edit_team'),
    path('workspace/team/<uuid:pk>/delete/', TeamDeleteView.as_view(), name='delete_team'),

    # 4. Team Membership (Edit Role / Leave)
    path('workspace/membership/<uuid:pk>/edit/', TeamMembershipUpdateView.as_view(), name='edit_membership'),
    path('workspace/membership/<uuid:pk>/leave/', TeamMembershipDeleteView.as_view(), name='leave_team'),

    # 5. Preferences (Availability)
    path('workspace/waitlist/<uuid:pk>/edit/', PreferenceApplicationUpdateView.as_view(), name='edit_preference'),
    path('workspace/waitlist/<uuid:pk>/delete/', PreferenceApplicationDeleteView.as_view(), name='delete_preference'),

    # 6. Connection Requests (FIXED: Matched names to Dashboard)
    path('workspace/connect/<uuid:pk>/edit/', ConnectionRequestUpdateView.as_view(), name='edit_request'),
    path('workspace/connect/<uuid:pk>/delete/', ConnectionRequestDeleteView.as_view(), name='delete_request'),

    # ====================================================
    # PROFILE MANAGEMENT
    # ====================================================
    path("dashboard/", dashboard_view, name="dashboard"),

    # Milestones
    path('dashboard/founder/timeline/', MilestoneListView.as_view(), name='manage_milestones'),
    path('dashboard/founder/timeline/new/', MilestoneCreateView.as_view(), name='milestone_create'),
    path('dashboard/founder/timeline/<uuid:pk>/edit/', MilestoneUpdateView.as_view(), name='milestone_edit'),
    path('dashboard/founder/timeline/<uuid:pk>/delete/', MilestoneDeleteView.as_view(), name='milestone_delete'),

    # Network
    path('dashboard/founder/network/', NetworkListView.as_view(), name='manage_network'),
    path('dashboard/founder/network/social/new/', SocialCreateView.as_view(), name='social_create'),
    path('dashboard/founder/network/social/<uuid:pk>/edit/', SocialUpdateView.as_view(), name='social_edit'),
    path('dashboard/founder/network/social/<uuid:pk>/delete/', SocialDeleteView.as_view(), name='social_delete'),
    path('dashboard/founder/network/contact/new/', ContactCreateView.as_view(), name='contact_create'),
    path('dashboard/founder/network/contact/<uuid:pk>/edit/', ContactUpdateView.as_view(), name='contact_edit'),
    path('dashboard/founder/network/contact/<uuid:pk>/delete/', ContactDeleteView.as_view(), name='contact_delete'),

    # Settings
    path('dashboard/founder/settings/', FounderSettingsView.as_view(), name='founder_settings'),

    # Services
    path('dashboard/founder/services/', ServiceListView.as_view(), name='manage_services'),
    path('dashboard/founder/services/new/', ServiceCreateView.as_view(), name='service_create'),
    path('dashboard/founder/services/<uuid:pk>/edit/', ServiceUpdateView.as_view(), name='service_edit'),
    path('dashboard/founder/services/<uuid:pk>/delete/', ServiceDeleteView.as_view(), name='service_delete'),

    # News
    path('news/<slug:slug>/', NewsDetailView.as_view(), name='news_detail'),
    path('dashboard/founder/news/', NewsListView.as_view(), name='manage_news_list'),
    path('dashboard/founder/news/create/', NewsCreateView.as_view(), name='news_create'),
    path('dashboard/founder/news/<slug:slug>/edit/', NewsUpdateView.as_view(), name='news_edit'),
    path('dashboard/founder/news/<slug:slug>/delete/', NewsDeleteView.as_view(), name='news_delete'),
    # ====================================================
    # EXPERT MANAGEMENT (FULL PAGE)
    # ====================================================

    # 1. Settings (Bio & CV)
    path('dashboard/expert/settings/', ExpertSettingsView.as_view(), name='expert_settings'),

    # 2. Headlines
    path('dashboard/expert/headlines/', HeadlineListView.as_view(), name='manage_headlines'),
    path('dashboard/expert/headlines/new/', HeadlineCreateView.as_view(), name='headline_create'),
    path('dashboard/expert/headlines/<uuid:pk>/edit/', HeadlineUpdateView.as_view(), name='headline_edit'),
    path('dashboard/expert/headlines/<uuid:pk>/delete/', HeadlineDeleteView.as_view(), name='headline_delete'),
# 3. Skills Matrix
    path('dashboard/expert/skills/', SkillListView.as_view(), name='manage_skills'),
    path('dashboard/expert/skills/new/', SkillCreateView.as_view(), name='skill_create'),
    path('dashboard/expert/skills/<uuid:pk>/edit/', SkillUpdateView.as_view(), name='skill_edit'),
    path('dashboard/expert/skills/<uuid:pk>/delete/', SkillDeleteView.as_view(), name='skill_delete'),

    # 4. Experience Timeline
    path('dashboard/expert/experience/', ExperienceListView.as_view(), name='manage_experience'),
    path('dashboard/expert/experience/new/', ExperienceCreateView.as_view(), name='experience_create'),
    path('dashboard/expert/experience/<uuid:pk>/edit/', ExperienceUpdateView.as_view(), name='experience_edit'),
    path('dashboard/expert/experience/<uuid:pk>/delete/', ExperienceDeleteView.as_view(), name='experience_delete'),
# 5. Project Portfolio
    path('dashboard/expert/projects/', ProjectListView.as_view(), name='manage_projects'),
    path('dashboard/expert/projects/new/', ProjectCreateView.as_view(), name='project_create'),
    path('dashboard/expert/projects/<uuid:pk>/edit/', ProjectUpdateView.as_view(), name='project_edit'),
    path('dashboard/expert/projects/<uuid:pk>/delete/', ProjectDeleteView.as_view(), name='project_delete'),

    # 6. Credentials (Degrees/Certs)
    path('dashboard/expert/credentials/', CredentialListView.as_view(), name='manage_credentials'),
    path('dashboard/expert/credentials/new/', CredentialCreateView.as_view(), name='credential_create'),
    path('dashboard/expert/credentials/<uuid:pk>/edit/', CredentialUpdateView.as_view(), name='credential_edit'),
    path('dashboard/expert/credentials/<uuid:pk>/delete/', CredentialDeleteView.as_view(), name='credential_delete'),
    # 7. Network (Socials & Contacts)
    path('dashboard/expert/network/', ExpertNetworkListView.as_view(), name='expert_network'),
    path('dashboard/expert/network/social/new/', ExpertSocialCreateView.as_view(), name='expert_social_create'),
    path('dashboard/expert/network/social/<uuid:pk>/edit/', ExpertSocialUpdateView.as_view(),
         name='expert_social_edit'),
    path('dashboard/expert/network/social/<uuid:pk>/delete/', ExpertSocialDeleteView.as_view(),
         name='expert_social_delete'),

    path('dashboard/expert/network/contact/new/', ExpertContactCreateView.as_view(), name='expert_contact_create'),
    path('dashboard/expert/network/contact/<uuid:pk>/edit/', ExpertContactUpdateView.as_view(),
         name='expert_contact_edit'),
    path('dashboard/expert/network/contact/<uuid:pk>/delete/', ExpertContactDeleteView.as_view(),
         name='expert_contact_delete'),

    # 8. Thoughts (Micro-Blog)
    path('dashboard/expert/thoughts/', ThoughtListView.as_view(), name='manage_thoughts'),
    path('dashboard/expert/thoughts/new/', ThoughtCreateView.as_view(), name='thought_create'),
    path('dashboard/expert/thoughts/<uuid:pk>/edit/', ThoughtUpdateView.as_view(), name='thought_edit'),
    path('dashboard/expert/thoughts/<uuid:pk>/delete/', ThoughtDeleteView.as_view(), name='thought_delete'),

    # 9. Job Preferences
    path('dashboard/expert/preferences/', PreferenceListView.as_view(), name='manage_preferences'),
    path('dashboard/expert/preferences/new/', PreferenceCreateView.as_view(), name='preference_create'),
    path('dashboard/expert/preferences/<uuid:pk>/edit/', PreferenceUpdateView.as_view(), name='preference_edit'),
    path('dashboard/expert/preferences/<uuid:pk>/delete/', PreferenceDeleteView.as_view(), name='preference_delete'),
# ====================================================
    # VISIONARY MANAGEMENT (FULL PAGE)
    # ====================================================

    # 1. Settings (Identity)
    path('dashboard/visionary/settings/', VisionarySettingsView.as_view(), name='visionary_settings'),
# 2. Learning Targets (Skills)
    path('dashboard/visionary/targets/', TargetListView.as_view(), name='visionary_targets'),
    path('dashboard/visionary/targets/new/', TargetCreateView.as_view(), name='target_create'),
    path('dashboard/visionary/targets/<uuid:pk>/edit/', TargetUpdateView.as_view(), name='target_edit'),
    path('dashboard/visionary/targets/<uuid:pk>/delete/', TargetDeleteView.as_view(), name='target_delete'),

    # 3. Growth Logs (Journal)
    path('dashboard/visionary/logs/', LogListView.as_view(), name='visionary_logs'),
    path('dashboard/visionary/logs/new/', LogCreateView.as_view(), name='log_create'),
    path('dashboard/visionary/logs/<uuid:pk>/edit/', LogUpdateView.as_view(), name='log_edit'),
    path('dashboard/visionary/logs/<uuid:pk>/delete/', LogDeleteView.as_view(), name='log_delete'),

    # 4. Vision Blocks (Essays)
    path('dashboard/visionary/blocks/', BlockListView.as_view(), name='visionary_blocks'),
    path('dashboard/visionary/blocks/new/', BlockCreateView.as_view(), name='block_create'),
    path('dashboard/visionary/blocks/<uuid:pk>/edit/', BlockUpdateView.as_view(), name='block_edit'),
    path('dashboard/visionary/blocks/<uuid:pk>/delete/', BlockDeleteView.as_view(), name='block_delete'),

    # 5. Certifications
    path('dashboard/visionary/certs/', CertListView.as_view(), name='visionary_certs'),
    path('dashboard/visionary/certs/new/', CertCreateView.as_view(), name='cert_create'),
    path('dashboard/visionary/certs/<uuid:pk>/edit/', CertUpdateView.as_view(), name='cert_edit'),
    path('dashboard/visionary/certs/<uuid:pk>/delete/', CertDeleteView.as_view(), name='cert_delete'),

    # 6. Projects (Portfolio)
    path('dashboard/visionary/projects/', VisProjectListView.as_view(), name='visionary_projects'),
    path('dashboard/visionary/projects/new/', VisProjectCreateView.as_view(), name='vis_project_create'),
    path('dashboard/visionary/projects/<uuid:pk>/edit/', VisProjectUpdateView.as_view(), name='vis_project_edit'),
    path('dashboard/visionary/projects/<uuid:pk>/delete/', VisProjectDeleteView.as_view(), name='vis_project_delete'),
    # ====================================================
    # HTMX: THE UNIVERSAL ENGINE
    # ====================================================
    path("dashboard/form/<str:model_name>/", get_dashboard_form, name="get_dashboard_form"),
    path("dashboard/form/<str:model_name>/<int:item_id>/", get_dashboard_form, name="get_dashboard_form"),
    path("dashboard/form/<str:model_name>/<uuid:item_id>/", get_dashboard_form, name="get_dashboard_form"),
    path("dashboard/form/<str:model_name>/<uuid:item_id>/", get_dashboard_form, name="get_dashboard_form_edit"),

    path("dashboard/manage/<str:model_name>/", manage_entity_data, name="manage_entity_data"),
    path("dashboard/manage/<str:model_name>/<int:item_id>/", manage_entity_data, name="manage_entity_data"),
    path("dashboard/manage/<str:model_name>/<uuid:item_id>/", manage_entity_data, name="manage_entity_data"),

    path("dashboard/delete/<str:model_name>/<int:item_id>/", delete_entity_item, name="delete_entity_item"),
    path("dashboard/delete/<str:model_name>/<uuid:item_id>/", delete_entity_item, name="delete_entity_item"),

    # HTMX: Profile Specifics
    path("dashboard/settings/", edit_profile, name="edit_profile"),
    path("htmx/identity/avatar/", update_avatar, name="update_avatar"),
    path("htmx/identity/cover/", update_cover, name="update_cover"),
    path("htmx/cv/update/", update_cv, name="update_cv"),
    path("htmx/profile/bio/", update_bio, name="update_bio"),
    path("htmx/visionary/status/", update_status, name="update_status"),

    # Backward Compatibility Aliases
    path("htmx/add/log/", get_dashboard_form, {'model_name': 'log'}, name="add_log"),
    path("htmx/add/project/", get_dashboard_form, {'model_name': 'vis_project'}, name="add_project"),
    path("htmx/add/skill/", get_dashboard_form, {'model_name': 'target'}, name="add_skill"),

    # ====================================================
    # OPERATIONS & INSPECTION
    # ====================================================
    path('ops/pool/<str:role_type>/', ops_views.ops_pool_browser, name='ops_pool_browser'),
    path('ops/inspect/<uuid:user_id>/', ops_views.inspect_user, name='inspect_user'),
    path('ops/toggle-verify/<uuid:user_id>/', ops_views.toggle_verify, name='ops_toggle_verify'),
    path('ops/toggle-active/<uuid:user_id>/', ops_views.toggle_active, name='ops_toggle_active'),
    path('ops/rate/<uuid:user_id>/<int:rating_value>/', ops_views.update_rating, name='ops_update_rating'),
    path('ops/approve/<str:model_type>/<uuid:item_id>/', ops_views.toggle_cluster_item_status, name='ops_approve_item'),
    path('ops/toggle-status/<str:model_type>/<uuid:item_id>/', ops_views.toggle_cluster_item_status,
         name='ops_toggle_item_status'),

    prefix_default_language=False
)

if settings.DEBUG:
    urlpatterns += static(settings.MEDIA_URL, document_root=settings.MEDIA_ROOT)
    urlpatterns += static(settings.STATIC_URL, document_root=settings.STATIC_ROOT)