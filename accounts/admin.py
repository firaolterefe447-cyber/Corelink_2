from django.contrib import admin
from django.utils.html import format_html
from django.utils.safestring import mark_safe
from django.utils.translation import gettext_lazy as _

# UNFOLD IMPORTS
from unfold.admin import ModelAdmin, TabularInline
from unfold.decorators import display

# 1. IMPORT MIXINS & MODELS
from operations.mixins import SecurityAuditMixin
from .models import (
    CustomUser, UniversalSocialLink, UniversalContactMethod,
    IDSequence, ApplicationRequest, CommunityContributor
)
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
# CUSTOM USER ADMIN
# =========================================================

@admin.register(CustomUser)
class CustomUserAdmin(SecurityAuditMixin, ModelAdmin):
    add_form = CustomUserAdminCreationForm
    form = CustomUserAdminCreationForm
    ordering = ('-date_joined',)

    list_display = [
        'display_header',
        'role',
        'phone_number',
        'is_verified',
        'profile_completeness',  # <--- NEW: Visual Bar
        'has_cv',  # <--- NEW: Paperclip Icon
        'last_login_display',  # <--- NEW: "2 hours ago"
        'is_active',
    ]

    list_filter = ['role', 'is_verified', 'is_staff', 'is_active', 'date_joined']
    search_fields = ['phone_number', 'full_name', 'telegram_handle', 'corelink_id']
    inlines = [ContactMethodInline, SocialLinkInline, ApplicationRequestInline]
    filter_horizontal = ('groups', 'user_permissions')

    add_fieldsets = (
        (None, {
            "classes": ("wide",),
            "fields": ("phone_number", "full_name", "role", "password", "confirm_password"),
        }),
    )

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
        (_("Permissions & Groups"), {
            "fields": ('groups', 'user_permissions'),
            "classes": ["tab-permissions"]
        }),
        (_("Timestamps"), {
            "fields": ('date_joined', 'last_login'),
            "classes": ["collapse"]
        }),
    )

    # --- FIXED HEADER (Inline CSS) ---
    @display(description=_("User Identity"))
    def display_header(self, obj):
        if obj.avatar:
            image_url = obj.avatar.url
        else:
            image_url = f"https://ui-avatars.com/api/?name={obj.full_name}&background=EBF4FF&color=7F9CF5"

        return format_html(
            '''
            <div style="display: flex; align-items: center; gap: 12px;">
                <div style="width: 40px; height: 40px; min-width: 40px; border-radius: 50%; overflow: hidden; border: 1px solid #e5e7eb;">
                    <img src="{}" style="width: 100%; height: 100%; object-fit: cover; display: block;" />
                </div>
                <div style="display: flex; flex-direction: column; line-height: 1.2;">
                    <span style="font-weight: 600; font-size: 14px; color: #374151;">{}</span>
                    <span style="font-size: 12px; color: #6b7280;">{}</span>
                </div>
            </div>
            ''',
            image_url,
            obj.full_name,
            obj.telegram_handle or obj.phone_number
        )

    @display(description=_("Profile"), label=True)
    def profile_completeness(self, obj):
        # Calculate a simple score
        score = 0
        if obj.full_name: score += 20
        if obj.avatar: score += 20
        if obj.email: score += 10
        if obj.phone_number: score += 20
        if obj.current_location: score += 10
        # Check if they have a CV (assuming the field is named 'cv_file' or similar)
        # If specific field doesn't exist, remove this line
        if hasattr(obj, 'cv_file') and obj.cv_file: score += 20

        # Determine Color
        color = "#ef4444"  # Red (Low)
        if score > 50: color = "#eab308"  # Yellow (Medium)
        if score > 80: color = "#22c55e"  # Green (High)

        return format_html(
            '''
            <div style="width: 100px; background-color: #e5e7eb; border-radius: 9999px; height: 8px;">
                <div style="width: {}%; background-color: {}; height: 8px; border-radius: 9999px;"></div>
            </div>
            <div style="font-size: 10px; color: #6b7280; margin-top: 4px;">{}% Complete</div>
            ''',
            score,
            color,
            score
        )

    # --- 2. CV INDICATOR ---
    @display(description=_("CV"), label=True)
    def has_cv(self, obj):
        # Change 'cv_file' to whatever your model field is named
        if hasattr(obj, 'cv_file') and obj.cv_file:
            return format_html(
                '<a href="{}" target="_blank" style="display: flex; align-items: center; justify-content: center; width: 30px; height: 30px; background: #dbeafe; color: #1e40af; border-radius: 50%; font-size: 14px; text-decoration: none;" title="Download CV">📎</a>',
                obj.cv_file.url
            )
        return format_html('<span style="color: #d1d5db; font-size: 18px;">&times;</span>')  # Gray X

    # --- 3. LAST SEEN (Human Readable) ---
    @display(description=_("Last Seen"), ordering="last_login")
    def last_login_display(self, obj):
        if not obj.last_login:
            return format_html('<span style="color: #d1d5db;">Never</span>')

        from django.utils.timesince import timesince
        from django.utils import timezone

        # Calculate time difference
        now = timezone.now()
        diff = now - obj.last_login

        # Color coding logic
        color = "#111827"  # Default Black
        if diff.days > 30:
            color = "#ef4444"  # Red (Inactive > 30 days)
        elif diff.days < 7:
            color = "#16a34a"  # Green (Active this week)

        return format_html(
            '<span style="color: {}; font-weight: 500;">{} ago</span>',
            color,
            timesince(obj.last_login).split(",")[0]  # Keep it short "2 days"
        )

# =========================================================
# OTHER ADMINS
# =========================================================

@admin.register(ApplicationRequest)
class ApplicationRequestAdmin(SecurityAuditMixin, ModelAdmin):
    ordering = ('-created_at',)
    list_display = ['user', 'role_type', 'status_badge', 'display_cv', 'created_at']
    list_filter = ['status', 'role_type', 'created_at']
    search_fields = ['user__full_name', 'user__phone_number']
    readonly_fields = ['submission_data']

    @display(description=_("Status"), label=True)
    def status_badge(self, obj):
        colors = {"PENDING": "amber", "APPROVED": "green", "REJECTED": "red"}
        return obj.get_status_display(), colors.get(obj.status, "gray")

    def display_cv(self, obj):
        if obj.cv_file:
            return format_html(
                '<a href="{}" target="_blank" style="color: #2563eb; font-weight: bold; display: flex; align-items: center; gap: 4px;"><span>📄</span> Download CV</a>',
                obj.cv_file.url
            )
        return mark_safe('<span style="color: #9ca3af;">No CV Attached</span>')
    display_cv.short_description = "Evidence"

@admin.register(CommunityContributor)
class CommunityContributorAdmin(SecurityAuditMixin, ModelAdmin):
    ordering = ('-created_at',)
    list_display = ['full_name', 'telegram_username', 'contribution_area', 'is_contacted', 'contact_status_badge', 'created_at']
    list_filter = ['is_contacted', 'created_at']
    search_fields = ['full_name', 'telegram_username', 'contribution_area']
    list_editable = ['is_contacted']

    @display(description=_("Status"), label=True)
    def contact_status_badge(self, obj):
        if obj.is_contacted: return "Done", "green"
        return "Waiting", "red"

@admin.register(IDSequence)
class IDSequenceAdmin(ModelAdmin):
    list_display = ['prefix', 'year', 'last_number']