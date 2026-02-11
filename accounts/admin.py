from django.contrib import admin
from django.contrib.auth.forms import UserChangeForm
from django.utils.html import format_html
from django.utils.safestring import mark_safe
from django.utils.translation import gettext_lazy as _
from django import forms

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
# CUSTOM FORMS (Fixes Username Validation Issues)
# =========================================================

class CustomUserChangeForm(UserChangeForm):
    """
    Overrides the default UserChangeForm to support phone_number as the username
    and prevent validation errors regarding the missing 'username' field.
    """

    class Meta:
        model = CustomUser
        fields = '__all__'
        field_classes = {'phone_number': forms.CharField}


# =========================================================
# INLINES (Enabling Add/Edit/Delete)
# =========================================================

class SocialLinkInline(TabularInline):
    model = UniversalSocialLink
    extra = 1  # CHANGED: Allows adding a new row immediately
    min_num = 0
    can_delete = True  # CHANGED: Ensures delete button exists
    tab = True
    fields = ('platform_name', 'url', 'order')


class ContactMethodInline(TabularInline):
    model = UniversalContactMethod
    extra = 1  # CHANGED: Allows adding a new row immediately
    min_num = 0
    can_delete = True  # CHANGED: Ensures delete button exists
    tab = True
    fields = ('type', 'value')


class ApplicationRequestInline(TabularInline):
    model = ApplicationRequest
    extra = 0
    tab = True
    # Removed 'readonly_fields' for status/notes so you can edit them
    readonly_fields = ['submission_data', 'created_at']
    fields = ['role_type', 'status', 'cv_file', 'admin_notes', 'created_at']
    can_delete = True  # CHANGED: Allowed deletion if necessary


# =========================================================
# CUSTOM USER ADMIN
# =========================================================

@admin.register(CustomUser)
class CustomUserAdmin(SecurityAuditMixin, ModelAdmin):
    add_form = CustomUserAdminCreationForm
    form = CustomUserChangeForm
    ordering = ('-date_joined',)

    list_display = [
        'display_header',
        'role',
        'public_link',  # The new interactive column
        'phone_number',
        'is_verified',
        'has_cv',
        'last_login_display',
        'is_active',
    ]

    list_filter = ['role', 'is_verified', 'is_staff', 'is_active', 'date_joined']
    search_fields = ['phone_number', 'full_name', 'telegram_handle', 'corelink_id']
    inlines = [ContactMethodInline, SocialLinkInline, ApplicationRequestInline]
    readonly_fields = ['public_link']

    fieldsets = (
        (_("Identity & Role"), {
            "fields": (
                'full_name', 'telegram_handle', 'role', 'corelink_id', 'public_link',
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

    # --- THE INTERACTIVE COPY LINK BUTTON ---
    @display(description=_("Public Profile URL"))
    def public_link(self, obj):
        url_path = obj.get_absolute_url()
        full_url = f"https://corelink.et{url_path}"

        # Unique ID for each row's button to handle the "Success" feedback
        btn_id = f"copy-btn-{obj.pk}"

        return format_html(
            '''
            <div style="display: flex; align-items: center; gap: 8px;">
                <code style="font-size: 10px; background: #f1f5f9; padding: 2px 6px; border-radius: 4px; color: #475569;">{}</code>
                <button type="button" id="{}" onclick="copyToClipboard('{}', '{}')" 
                    style="cursor: pointer; background: #4f46e5; color: white; border: none; padding: 4px 8px; border-radius: 4px; font-size: 12px; display: flex; align-items: center; justify-content: center; transition: all 0.2s;" 
                    title="Copy Link">
                    <span id="icon-{}">📋</span>
                </button>
                <script>
                    function copyToClipboard(text, btnId) {{
                        navigator.clipboard.writeText(text).then(() => {{
                            const icon = document.getElementById('icon-' + btnId);
                            const btn = document.getElementById(btnId);
                            icon.innerText = '✅';
                            btn.style.background = '#16a34a';
                            setTimeout(() => {{
                                icon.innerText = '📋';
                                btn.style.background = '#4f46e5';
                            }}, 2000);
                        }});
                    }}
                </script>
            </div>
            ''',
            url_path, btn_id, full_url, btn_id, btn_id
        )

    # --- REMAINDER OF YOUR EXISTING METHODS (display_header, has_cv, last_login_display) ---
    @display(description=_("User Identity"))
    def display_header(self, obj):
        image_url = obj.avatar.url if obj.avatar else f"https://ui-avatars.com/api/?name={obj.full_name}&background=EBF4FF&color=7F9CF5"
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
            image_url, obj.full_name, obj.telegram_handle or obj.phone_number
        )

    @display(description=_("CV"), label=True)
    def has_cv(self, obj):
        latest_app = obj.application_requests.order_by('-created_at').first()
        if latest_app and latest_app.cv_file:
            return format_html(
                '<a href="{}" target="_blank" style="display: flex; align-items: center; justify-content: center; width: 30px; height: 30px; background: #dbeafe; color: #1e40af; border-radius: 50%; font-size: 14px; text-decoration: none;">📎</a>',
                latest_app.cv_file.url)
        return format_html('<span style="color: #d1d5db; font-size: 18px;">&times;</span>')

    @display(description=_("Last Seen"), ordering="last_login")
    def last_login_display(self, obj):
        if not obj.last_login: return format_html('<span style="color: #d1d5db;">Never</span>')
        from django.utils.timesince import timesince
        from django.utils import timezone
        diff = timezone.now() - obj.last_login
        color = "#ef4444" if diff.days > 30 else "#16a34a" if diff.days < 7 else "#111827"
        return format_html('<span style="color: {}; font-weight: 500;">{} ago</span>', color,
                           timesince(obj.last_login).split(",")[0])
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
    list_display = ['full_name', 'telegram_username', 'contribution_area', 'is_contacted', 'contact_status_badge',
                    'created_at']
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