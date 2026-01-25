from django.contrib import admin
from django.urls import path, include
from django.conf import settings
from django.conf.urls.static import static
from profiles.views import public_profile_view
# --- VIEW IMPORTS ---
from operations import views as ops_views
from core.views import index_view
from accounts.views import login_view, logout_view
from profiles.views import (
    # 1. Public & Onboarding
    join_gate_view,
    submit_application,
    # public_profile_view,  <-- REMOVED

    # 2. Main Dashboard
    dashboard_view,

    # 3. Universal Modal Engine (The "Form Loader")
    get_dashboard_form,

    # 4. Universal Data Handler (The "Saver")
    manage_entity_data,
    delete_entity_item,

    # 5. Profile Specifics (Bio, Avatar)
    update_avatar,
    update_bio,
)

urlpatterns = [
    # --- System ---

    path("admin/", admin.site.urls),
    path("reload/", include("django_browser_reload.urls")),

    # --- Public Pages ---
    path("", index_view, name="home"),
    path("join/", join_gate_view, name="join_gate"),
    path("apply/", submit_application, name="submit_application"),
    # path("p/<str:corelink_id>/", public_profile_view, name="public_profile"), <-- REMOVED

    # --- Authentication ---
    path("login/", login_view, name="login"),
    path("logout/", logout_view, name="logout"),

    # --- Main Dashboard ---
    path("dashboard/", dashboard_view, name="dashboard"),

    # ====================================================
    # HTMX: THE UNIVERSAL ENGINE (Clean & Consolidated)
    # ====================================================

    # 1. FORM LOADER (Modal)
    path("dashboard/form/<str:model_name>/", get_dashboard_form, name="get_dashboard_form"),
    path("dashboard/form/<str:model_name>/<uuid:item_id>/", get_dashboard_form, name="get_dashboard_form_edit"),

    # 2. DATA MANAGER (Create & Update)
    path("dashboard/manage/<str:model_name>/", manage_entity_data, name="manage_entity_data"),
    path("dashboard/manage/<str:model_name>/<uuid:item_id>/", manage_entity_data, name="manage_entity_data_edit"),

    # 3. UNIVERSAL DELETE
    path("htmx/delete/<str:model_name>/<uuid:item_id>/", delete_entity_item, name="delete_entity_item"),

    # ====================================================
    # HTMX: PROFILE SPECIFICS
    # ====================================================

    # Avatar Upload
    path("htmx/identity/avatar/", update_avatar, name="update_avatar"),

    # Bio & Identity Updates
    path("htmx/profile/bio/", update_bio, name="update_bio"),
# Public Profile Route (Matches ID or Name)
path("p/<str:identifier>/", public_profile_view, name="public_profile"),
    path('ops/pool/<str:role_type>/', ops_views.ops_pool_browser, name='ops_pool_browser'),

    # --- INSPECTION & ACTIONS ---
    path('ops/inspect/<uuid:user_id>/', ops_views.inspect_user, name='inspect_user'),
    path('ops/toggle-verify/<uuid:user_id>/', ops_views.toggle_verify, name='ops_toggle_verify'),
    path('ops/toggle-active/<uuid:user_id>/', ops_views.toggle_active, name='ops_toggle_active'),
path('ops/rate/<uuid:user_id>/<int:rating_value>/', ops_views.update_rating, name='ops_update_rating'),
path('ops/approve/<str:model_type>/<uuid:item_id>/', ops_views.toggle_cluster_item_status, name='ops_approve_item'),
path('ops/toggle-status/<str:model_type>/<uuid:item_id>/', ops_views.toggle_cluster_item_status, name='ops_toggle_item_status'),
]

# --- Static & Media (Dev Mode) ---
if settings.DEBUG:
    urlpatterns += static(settings.MEDIA_URL, document_root=settings.MEDIA_ROOT)
    urlpatterns += static(settings.STATIC_URL, document_root=settings.STATIC_ROOT)