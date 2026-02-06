from django.contrib import admin
from django.contrib.auth.admin import UserAdmin as BaseUserAdmin
from django.utils.html import format_html
from django.utils.safestring import mark_safe
from django.utils.translation import gettext_lazy as _

# UNFOLD IMPORTS
from unfold.admin import ModelAdmin, TabularInline
from unfold.decorators import display

# 1. IMPORT THE MIXIN & MODELS
from operations.mixins import SecurityAuditMixin
from .models import (
    CustomUser, UniversalSocialLink, UniversalContactMethod,
    IDSequence, ApplicationRequest, CommunityContributor
)

# 2. IMPORT THE DEDICATED ADMIN FORM
from .forms import CustomUserAdminCreationForm

# =========================================================
# INLINES
# =========================================================

class SocialLinkInline(TabularInline):
    model = UniversalSocialLink
    extra = 0
    tab = True

class ContactMethodInline(TabularInline):
    model = UniversalContactMethod
    extra = 0
    tab = True

class ApplicationRequestInline(TabularInline):
    model = ApplicationRequest
    extra = 0
    tab = True
    readonly_fields = ['role_type', 'status', 'submission_data']
    fields = ['role_type', 'status', 'submission_data', 'cv_file']
    can_delete = False

# =========================================================
# 2. CUSTOM USER ADMIN
# =========================================================

@admin.register(CustomUser)
class CustomUserAdmin(SecurityAuditMixin, BaseUserAdmin, ModelAdmin):
    """
    Custom User Admin. Uses CustomUserAdminCreationForm to fix
    the silent validation errors on creation.
    """

    # FIXED: Using the dedicated Admin form instead of BaseRegistrationForm
    add_form = CustomUserAdminCreationForm

    ordering = ['-date_joined']
    filter_horizontal = ('groups', 'user_permissions')

    # FIXED: Matching fields to CustomUserAdminCreationForm
    add_fieldsets = (
        (None, {
            "classes": ("wide",),
            "fields": ("phone_number", "full_name", "role", "password", "confirm_password"),
        }),
    )

    list_display = [
        'display_header', 'display_role_badge', 'phone_number',
        'is_verified', 'current_location', 'is_active'
    ]
    list_filter = ['role', 'is_verified', 'is_staff', 'current_location']
    search_fields = ['phone_number', 'full_name', 'telegram_handle', 'corelink_id']

    inlines = [ContactMethodInline, SocialLinkInline, ApplicationRequestInline]

    fieldsets = (
        (_("Identity & Role"), {
            "fields": (
                'full_name', 'telegram_handle', 'role', 'corelink_id',
                'current_location', 'avatar', 'cover_image', 'is_verified'
            ),
            "classes": ["tab-identity"]
        }),
        (_("Security & Access"), {
            "fields": ('phone_number', 'password', 'is_active', 'is_staff', 'is_superuser'),
            "classes": ["tab-security"]
        }),
        # 👇 NEW DEDICATED SECTION FOR PERMISSIONS
        (_("Permissions & Groups"), {
            "fields": ('groups', 'user_permissions'),
            "classes": ["tab-permissions"]
        }),
    )

    @display(description=_("User Identity"), header=True)
    def display_header(self, obj):
        avatar_url = obj.avatar.url if obj.avatar else None
        return [obj.full_name, obj.telegram_handle or obj.phone_number, avatar_url]

    @display(description=_("Role"), label=True)
    def display_role_badge(self, obj):
        colors = {"FOUNDER": "purple", "EXPERT": "emerald", "VISIONARY": "blue", "ADMIN": "red"}
        return obj.role, colors.get(obj.role, "gray")

# =========================================================
# 3. APPLICATIONS & CONTRIBUTORS
# =========================================================

@admin.register(ApplicationRequest)
class ApplicationRequestAdmin(SecurityAuditMixin, ModelAdmin):
    list_display = ['user', 'role_type', 'status_badge', 'display_cv', 'created_at']
    list_filter = ['status', 'role_type']
    search_fields = ['user__full_name', 'user__phone_number']
    readonly_fields = ['submission_data']

    @display(description=_("Status"), label=True)
    def status_badge(self, obj):
        colors = {"PENDING": "amber", "APPROVED": "green", "REJECTED": "red"}
        return obj.get_status_display(), colors.get(obj.status, "gray")

    def display_cv(self, obj):
        if obj.cv_file:
            return format_html(
                '<a href="{}" target="_blank" class="font-bold text-blue-600 hover:text-blue-800 flex items-center gap-1"><span>📄</span> Download CV</a>',
                obj.cv_file.url
            )
        return mark_safe('<span class="text-gray-400">No CV Attached</span>')
    display_cv.short_description = "Evidence"

@admin.register(CommunityContributor)
class CommunityContributorAdmin(SecurityAuditMixin, ModelAdmin):
    list_display = ['full_name', 'telegram_username', 'contribution_area', 'is_contacted', 'contact_status_badge',
                    'created_at']
    list_filter = ['is_contacted']
    search_fields = ['full_name', 'telegram_username', 'contribution_area']
    list_editable = ['is_contacted']

    @display(description=_("Status"), label=True)
    def contact_status_badge(self, obj):
        if obj.is_contacted: return "Done", "green"
        return "Waiting", "red"

@admin.register(IDSequence)
class IDSequenceAdmin(ModelAdmin):
    list_display = ['prefix', 'year', 'last_number']