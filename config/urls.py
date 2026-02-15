from django.contrib import admin
from django.urls import path, include
from django.conf import settings
from django.conf.urls.static import static
from django.conf.urls.i18n import i18n_patterns

# --- VIEW IMPORTS ---
from core.views import index_view,telegram_webhook
from content import views as content_views
from operations import views as ops_views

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
    edit_profile,  # From New Code
    update_status  # From New Code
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

    # --- NEW ONBOARDING (The Airlock) ---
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
    # HTMX: THE UNIVERSAL ENGINE (MERGED & SAFE)
    # ====================================================

    # 1. FORM LOADER (Modal)
    # ----------------------------------------------------
    # Case A: Create New (No ID)
    path("dashboard/form/<str:model_name>/", get_dashboard_form, name="get_dashboard_form"),

    # Case B: Edit Existing (With ID)
    # We include BOTH names so your Old templates AND New templates work.
    path("dashboard/form/<str:model_name>/<uuid:item_id>/", get_dashboard_form, name="get_dashboard_form"),
    # New Unified Name
    path("dashboard/form/<str:model_name>/<uuid:item_id>/", get_dashboard_form, name="get_dashboard_form_edit"),
    # Old Specific Name (Backup)

    # 2. DATA MANAGER (Save & Update)
    # ----------------------------------------------------
    # Case A: Create New (No ID)
    path("dashboard/manage/<str:model_name>/", manage_entity_data, name="manage_entity_data"),

    # Case B: Edit Existing (With ID)
    path("dashboard/manage/<str:model_name>/<uuid:item_id>/", manage_entity_data, name="manage_entity_data"),
    # New Unified Name
    path("dashboard/manage/<str:model_name>/<uuid:item_id>/", manage_entity_data, name="manage_entity_data_edit"),
    # Old Specific Name (Backup)

    # 3. UNIVERSAL DELETE
    path("htmx/delete/<str:model_name>/<uuid:item_id>/", delete_entity_item, name="delete_entity_item"),

    # ====================================================
    # HTMX: PROFILE SPECIFICS & SHORTCUTS
    # ====================================================

    # Settings & Identity (New & Old Combined)
    path("dashboard/settings/", edit_profile, name="edit_profile"),
    path("htmx/identity/avatar/", update_avatar, name="update_avatar"),
    path("htmx/identity/cover/", update_cover, name="update_cover"),

    # Bio, Narrative & Status
    path("htmx/profile/bio/", update_bio, name="update_bio"),
    path("htmx/profile/narrative/", update_bio, {'mode': 'edit'}, name="edit_narrative"),  # New Shortcut
    path("htmx/visionary/status/", update_status, name="update_status"),
    path("htmx/profile/status/", edit_profile, name="edit_status"),

    # Visionary Shortcuts (Hardcoded Model Names for convenience)
    path("htmx/add/log/", get_dashboard_form, {'model_name': 'log'}, name="add_log"),
    path("htmx/save/log/", manage_entity_data, {'model_name': 'log'}, name="save_log"),
    path("htmx/add/project/", get_dashboard_form, {'model_name': 'vis_project'}, name="add_project"),
    path("htmx/add/skill/", get_dashboard_form, {'model_name': 'target'}, name="add_skill"),
    path("htmx/add/cert/", get_dashboard_form, {'model_name': 'cert'}, name="add_cert"),

    # ====================================================
    # OPERATIONS & INSPECTION
    # ====================================================
    path('ops/pool/<str:role_type>/', ops_views.ops_pool_browser, name='ops_pool_browser'),

    # --- INSPECTION & ACTIONS ---
    path('ops/inspect/<uuid:user_id>/', ops_views.inspect_user, name='inspect_user'),
    path('ops/toggle-verify/<uuid:user_id>/', ops_views.toggle_verify, name='ops_toggle_verify'),
    path('ops/toggle-active/<uuid:user_id>/', ops_views.toggle_active, name='ops_toggle_active'),
    path('ops/rate/<uuid:user_id>/<int:rating_value>/', ops_views.update_rating, name='ops_update_rating'),
    path('telegram-webhook/', telegram_webhook, name='telegram_webhook'),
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