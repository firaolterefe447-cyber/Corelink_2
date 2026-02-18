from django.contrib import admin
from django.urls import path, include
from django.conf import settings
from django.conf.urls.static import static
from django.conf.urls.i18n import i18n_patterns

# --- VIEW IMPORTS ---
from core.views import index_view, telegram_webhook
from content import views as content_views
from operations import views as ops_views
from workspace.views import (
    WorkspaceDashboardView,

    visionary_action_page,
    # --- NEW FORM VIEWS ---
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
    dashboard_view,FounderSettingsView, MilestoneListView, MilestoneCreateView, MilestoneUpdateView, MilestoneDeleteView,
    ServiceListView, ServiceCreateView, ServiceUpdateView, ServiceDeleteView,
    NewsListView, NewsCreateView, NewsUpdateView, NewsDeleteView,NewsDetailView,

    # Universal Engines (HTMX)
    get_dashboard_form,
    manage_entity_data,
    delete_entity_item,NetworkListView,
    SocialCreateView, SocialUpdateView, SocialDeleteView,
    ContactCreateView, ContactUpdateView, ContactDeleteView,

    # Profile Specifics (HTMX)
    update_avatar,
    update_cover,
    update_bio,
    edit_profile,
    update_status,
    update_cv,

    NewsCreateView,
    NewsUpdateView,
    NewsDeleteView,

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
# VISIONARY WORKSPACE
    path('workspace/visionary/actions/', visionary_action_page, name='visionary_action_page'),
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
# 4. Milestones (Replaces Modal)
    path('dashboard/founder/timeline/', MilestoneListView.as_view(), name='manage_milestones'),
    path('dashboard/founder/timeline/new/', MilestoneCreateView.as_view(), name='milestone_create'),
    path('dashboard/founder/timeline/<uuid:pk>/edit/', MilestoneUpdateView.as_view(), name='milestone_edit'),
    path('dashboard/founder/timeline/<uuid:pk>/delete/', MilestoneDeleteView.as_view(), name='milestone_delete'),
    # --- Main Dashboard ---
    path("dashboard/", dashboard_view, name="dashboard"),
    # 5. Network Console (Replaces Social/Contact Modals)
    path('dashboard/founder/network/', NetworkListView.as_view(), name='manage_network'),

    # Social CRUD
    path('dashboard/founder/network/social/new/', SocialCreateView.as_view(), name='social_create'),
    path('dashboard/founder/network/social/<uuid:pk>/edit/', SocialUpdateView.as_view(), name='social_edit'),
    path('dashboard/founder/network/social/<uuid:pk>/delete/', SocialDeleteView.as_view(), name='social_delete'),

    # Contact CRUD
    path('dashboard/founder/network/contact/new/', ContactCreateView.as_view(), name='contact_create'),
    path('dashboard/founder/network/contact/<uuid:pk>/edit/', ContactUpdateView.as_view(), name='contact_edit'),
    path('dashboard/founder/network/contact/<uuid:pk>/delete/', ContactDeleteView.as_view(), name='contact_delete'),
    # ====================================================
    # HTMX: THE UNIVERSAL ENGINE (FIXED)
    # ====================================================
    # KEY FIX: All variants (Int/UUID) must share the SAME NAME
    # so {% url %} works for both without changing the template.
    # FOUNDER NEWS ENGINE
    # ====================================================
    # ====================================================
    # WORKSPACE & REQUESTS
    # ====================================================
    path('workspace/dashboard/', WorkspaceDashboardView.as_view(), name='workspace_dashboard'),

    # --- NEW CREATION FORMS ---
    path('workspace/challenge/new/', BusinessChallengeCreateView.as_view(), name='submit_challenge'),
    path('workspace/need/new/', CompanyNeedCreateView.as_view(), name='submit_need'),
    path('workspace/team/new/', TeamCreateView.as_view(), name='submit_team'),

    # Note: This URL captures the team_id to know which team the user is joining
    path('workspace/team/<uuid:team_id>/join/', TeamMembershipCreateView.as_view(), name='join_team'),

    path('workspace/waitlist/apply/', PreferenceApplicationCreateView.as_view(), name='submit_preference'),
    path('workspace/connect/request/', ConnectionRequestCreateView.as_view(), name='submit_connection'),

path('dashboard/founder/settings/', FounderSettingsView.as_view(), name='founder_settings'),

    # 2. Service Management (Replaces Service Modal)
    path('dashboard/founder/services/', ServiceListView.as_view(), name='manage_services'),
    path('dashboard/founder/services/new/', ServiceCreateView.as_view(), name='service_create'),
    path('dashboard/founder/services/<uuid:pk>/edit/', ServiceUpdateView.as_view(), name='service_edit'),
    path('dashboard/founder/services/<uuid:pk>/delete/', ServiceDeleteView.as_view(), name='service_delete'),
path('dashboard/founder/news/', NewsListView.as_view(), name='manage_news_list'),
    path('dashboard/founder/news/create/', NewsCreateView.as_view(), name='news_create'),
    path('dashboard/founder/news/<slug:slug>/edit/', NewsUpdateView.as_view(), name='news_edit'),
    path('dashboard/founder/news/<slug:slug>/delete/', NewsDeleteView.as_view(), name='news_delete'),

    # --- ADD THIS MISSING LINE BELOW ---
    # Public News Article View
    path('news/<slug:slug>/', NewsDetailView.as_view(), name='news_detail'),
    # 3. News Management (Replaces News Modal)
    path('dashboard/founder/news/', NewsListView.as_view(), name='manage_news_list'),
    path('dashboard/founder/news/create/', NewsCreateView.as_view(), name='news_create'),
    path('dashboard/founder/news/<slug:slug>/edit/', NewsUpdateView.as_view(), name='news_edit'),
    path('dashboard/founder/news/<slug:slug>/delete/', NewsDeleteView.as_view(), name='news_delete'),
    # Dashboard (Management)

    path('dashboard/news/create/', NewsCreateView.as_view(), name='news_create'),
    path('dashboard/news/<slug:slug>/edit/', NewsUpdateView.as_view(), name='news_edit'),
    path('dashboard/news/<slug:slug>/delete/', NewsDeleteView.as_view(), name='news_delete'),
path("dashboard/form/<str:model_name>/<uuid:item_id>/", get_dashboard_form, name="get_dashboard_form_edit"),
    # Public View

    # 1. FORM LOADER (Modal)
    path("dashboard/form/<str:model_name>/", get_dashboard_form, name="get_dashboard_form"),
    path("dashboard/form/<str:model_name>/<int:item_id>/", get_dashboard_form, name="get_dashboard_form"),
    path("dashboard/form/<str:model_name>/<uuid:item_id>/", get_dashboard_form, name="get_dashboard_form"),

    # 2. DATA MANAGER (Save & Update)
    path("dashboard/manage/<str:model_name>/", manage_entity_data, name="manage_entity_data"),
    path("dashboard/manage/<str:model_name>/<int:item_id>/", manage_entity_data, name="manage_entity_data"),
    path("dashboard/manage/<str:model_name>/<uuid:item_id>/", manage_entity_data, name="manage_entity_data"),

    # 3. UNIVERSAL DELETE
    path("dashboard/delete/<str:model_name>/<int:item_id>/", delete_entity_item, name="delete_entity_item"),
    path("dashboard/delete/<str:model_name>/<uuid:item_id>/", delete_entity_item, name="delete_entity_item"),

    # ====================================================
    # HTMX: PROFILE SPECIFICS & SHORTCUTS
    # ====================================================

    # Settings & Identity
    path("dashboard/settings/", edit_profile, name="edit_profile"),
    path("htmx/identity/avatar/", update_avatar, name="update_avatar"),
    path("htmx/identity/cover/", update_cover, name="update_cover"),
    path("htmx/cv/update/", update_cv, name="update_cv"),

    # Bio, Narrative & Status
    path("htmx/profile/bio/", update_bio, name="update_bio"),
    path("htmx/visionary/status/", update_status, name="update_status"),

    # Workspace & Requests
    path('workspace/dashboard/', WorkspaceDashboardView.as_view(), name='workspace_dashboard'),

# Backward Compatibility Aliases (Add these if your old buttons break)
    path("htmx/add/log/", get_dashboard_form, {'model_name': 'log'}, name="add_log"),
    path("htmx/add/project/", get_dashboard_form, {'model_name': 'vis_project'}, name="add_project"),
    path("htmx/add/skill/", get_dashboard_form, {'model_name': 'target'}, name="add_skill"),
    # ====================================================
    # OPERATIONS & INSPECTION
    # ====================================================
    path('ops/pool/<str:role_type>/', ops_views.ops_pool_browser, name='ops_pool_browser'),

    # --- INSPECTION & ACTIONS ---
    path('ops/inspect/<uuid:user_id>/', ops_views.inspect_user, name='inspect_user'),
    path('ops/toggle-verify/<uuid:user_id>/', ops_views.toggle_verify, name='ops_toggle_verify'),
    path('ops/toggle-active/<uuid:user_id>/', ops_views.toggle_active, name='ops_toggle_active'),
    path('ops/rate/<uuid:user_id>/<int:rating_value>/', ops_views.update_rating, name='ops_update_rating'),

    # Generic Ops Items
    path('ops/approve/<str:model_type>/<uuid:item_id>/', ops_views.toggle_cluster_item_status, name='ops_approve_item'),
    path('ops/toggle-status/<str:model_type>/<uuid:item_id>/', ops_views.toggle_cluster_item_status,
         name='ops_toggle_item_status'),

    prefix_default_language=False
)

# --- Static & Media (Dev Mode) ---
if settings.DEBUG:
    urlpatterns += static(settings.MEDIA_URL, document_root=settings.MEDIA_ROOT)
    urlpatterns += static(settings.STATIC_URL, document_root=settings.STATIC_ROOT)