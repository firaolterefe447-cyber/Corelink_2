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
    TeamRequestCreateView,
    SupportRequestCreateView
)

# --- PROFILE VIEW IMPORTS ---
from profiles.views import (
    # Core Profile Views
    public_profile_view,
    dashboard_view,

    # Universal Engines (HTMX)
    get_dashboard_form,
    manage_entity_data,
    delete_entity_item,

    # Profile Specifics (HTMX)
    update_avatar,
    update_cover,
    update_bio,
    edit_profile,
    update_status,
    update_cv,
    ManageNewsListView,
    NewsCreateView,
    NewsUpdateView,
    NewsDeleteView,
    NewsDetailView,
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

    # --- Main Dashboard ---
    path("dashboard/", dashboard_view, name="dashboard"),

    # ====================================================
    # HTMX: THE UNIVERSAL ENGINE (FIXED)
    # ====================================================
    # KEY FIX: All variants (Int/UUID) must share the SAME NAME
    # so {% url %} works for both without changing the template.
    # FOUNDER NEWS ENGINE
    # ====================================================

    # Dashboard (Management)
    path('dashboard/news/', ManageNewsListView.as_view(), name='manage_news_list'),
    path('dashboard/news/create/', NewsCreateView.as_view(), name='news_create'),
    path('dashboard/news/<slug:slug>/edit/', NewsUpdateView.as_view(), name='news_edit'),
    path('dashboard/news/<slug:slug>/delete/', NewsDeleteView.as_view(), name='news_delete'),
path("dashboard/form/<str:model_name>/<uuid:item_id>/", get_dashboard_form, name="get_dashboard_form_edit"),
    # Public View
    path('news/<slug:slug>/', NewsDetailView.as_view(), name='news_detail'),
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
    path('apply/team/', TeamRequestCreateView.as_view(), name='create_team'),
    path('apply/support/', SupportRequestCreateView.as_view(), name='create_support'),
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