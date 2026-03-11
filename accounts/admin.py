from django.contrib import admin
from django.contrib.auth.forms import UserChangeForm
from django.core.exceptions import ObjectDoesNotExist
from django.utils import timezone
from django.utils.html import format_html
from django.utils.safestring import mark_safe
from django.utils.timesince import timesince
from django.utils.translation import gettext_lazy as _
from django import forms

# =========================================================
# UNFOLD IMPORTS (Strictly Unfold - No Django Overrides)
# =========================================================
from unfold.admin import ModelAdmin, TabularInline
from unfold.decorators import display

# =========================================================
# INTERNAL IMPORTS
# =========================================================
from operations.mixins import SecurityAuditMixin
from .models import (
    CustomUser, UniversalSocialLink, UniversalContactMethod,
    IDSequence, ApplicationRequest, CommunityContributor,
    StaffUser
)
from profiles.models import CompanyMember
from .forms import CustomUserAdminCreationForm


# =========================================================
# HELPER: DYNAMIC PROFILE RESOLVER
# =========================================================
def get_user_profile(user):
    """Safely retrieves whichever specific role profile the user has."""
    try:
        return user.expert_profile
    except ObjectDoesNotExist:
        pass
    try:
        return user.visionary_profile
    except ObjectDoesNotExist:
        pass
    try:
        return user.founder_profile
    except ObjectDoesNotExist:
        pass
    return None


# =========================================================
# 1. CUSTOM FORMS
# =========================================================

class CustomUserChangeForm(UserChangeForm):
    # INJECT CUSTOM RATING FIELD
    admin_rating = forms.IntegerField(
        min_value=0, max_value=5, required=False,
        label=_("Profile Admin Rating"),
        help_text=_(
            "Curate the user's rating (0-5). Automatically syncs to their active Expert, Visionary, or Founder profile.")
    )

    # INJECT RATING LOCK FIELD
    is_rating_locked = forms.BooleanField(
        required=False,
        label=_("Admin Rating Lock"),
        help_text=_("Check this to stop the AI Oracle from auto-updating this rating.")
    )

    class Meta:
        model = CustomUser
        fields = '__all__'
        field_classes = {'phone_number': forms.CharField}

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        if self.instance and self.instance.pk:
            profile = get_user_profile(self.instance)
            if profile:
                self.fields['admin_rating'].initial = profile.admin_rating
                self.fields['is_rating_locked'].initial = getattr(profile, 'is_rating_locked', False)
            else:
                self.fields['admin_rating'].disabled = True
                self.fields['is_rating_locked'].disabled = True
                self.fields['admin_rating'].help_text = _("User does not have an active profile yet. Cannot set rating.")
                self.fields['is_rating_locked'].help_text = _("Profile required to lock rating.")


class StaffUserForm(forms.ModelForm):
    password = forms.CharField(
        widget=forms.PasswordInput(),
        required=False,
        help_text=_("Leave blank to keep current password.")
    )

    class Meta:
        model = StaffUser
        fields = ('full_name', 'phone_number', 'password', 'is_active', 'is_staff', 'is_superuser', 'groups')

    def save(self, commit=True):
        user = super().save(commit=False)
        if self.cleaned_data.get("password"):
            user.set_password(self.cleaned_data["password"])
        if commit:
            user.save()
            self.save_m2m()
        return user


# =========================================================
# 2. INLINES
# =========================================================

class CompanyMemberInline(TabularInline):
    model = CompanyMember
    extra = 0
    fields =['company', 'role', 'job_title', 'is_active']
    readonly_fields = ['company']
    can_delete = False
    show_change_link = True
    tab = True

class SocialLinkInline(TabularInline):
    model = UniversalSocialLink
    extra = 1
    can_delete = True
    tab = True
    fields = ('platform_name', 'url', 'order')

class ContactMethodInline(TabularInline):
    model = UniversalContactMethod
    extra = 1
    can_delete = True
    tab = True
    fields = ('type', 'value')

class ApplicationRequestInline(TabularInline):
    model = ApplicationRequest
    extra = 0
    tab = True
    readonly_fields =['submission_data', 'created_at']
    fields =['role_type', 'status', 'cv_file', 'admin_notes', 'created_at']
    can_delete = True


# =========================================================
# 3. MAIN USER ADMIN
# =========================================================

@admin.register(CustomUser)
class CustomUserAdmin(SecurityAuditMixin, ModelAdmin):
    add_form = CustomUserAdminCreationForm
    form = CustomUserChangeForm
    ordering = ('-date_joined',)

    list_display =[
        'display_header',
        'display_companies',
        'role',
        'public_link',
        'phone_number',
        'is_verified',
        'selection_badge',     # <-- NEW: Visual Badge for Pinned Status
        'is_selected',         # <-- NEW: The actual toggle checkbox to PIN user
        'visibility_badge',    # <-- THE NEW VISUAL BADGE (Banned or Visible)
        'is_nexus_visible',    # <-- The actual toggle checkbox
        'user_rating_display',
        'is_active',
    ]

    # You can quickly ban or pin someone by toggling these right from the list view!
    list_editable = ['is_verified', 'is_nexus_visible', 'is_selected']
    list_filter =['role', 'is_selected', 'is_nexus_visible', 'is_verified', 'is_staff', 'is_active', 'date_joined']
    search_fields =['phone_number', 'full_name', 'telegram_handle', 'corelink_id']

    inlines = [CompanyMemberInline, ContactMethodInline, SocialLinkInline, ApplicationRequestInline]
    readonly_fields =['public_link']

    fieldsets = (
        (_("Identity & Role"), {
            "fields": (
                'full_name', 'telegram_handle', 'role', 'corelink_id', 'public_link',
                'current_location', 'avatar', 'cover_image', 'is_verified',
                ('admin_rating', 'is_rating_locked')
            ),
            "classes":["tab-identity"]
        }),
        (_("🛡️ Public Moderation & Curation"), {
            "fields": ('is_nexus_visible', 'is_selected'),
            "description": "Uncheck 'Visible' to BAN the user from the public feed. Check 'Admin Selected' to PIN them to the top of the feed.",
            "classes": ["collapse"]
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
            "classes":["collapse"]
        }),
    )

    def get_queryset(self, request):
        qs = super().get_queryset(request)
        return qs.select_related('expert_profile', 'visionary_profile', 'founder_profile')

    def save_model(self, request, obj, form, change):
        super().save_model(request, obj, form, change)
        profile = get_user_profile(obj)
        if profile:
            rating = form.cleaned_data.get('admin_rating')
            is_locked = form.cleaned_data.get('is_rating_locked')
            update_fields =[]
            if rating is not None and getattr(profile, 'admin_rating', None) != rating:
                profile.admin_rating = rating
                update_fields.append('admin_rating')
            if is_locked is not None and getattr(profile, 'is_rating_locked', None) != is_locked:
                profile.is_rating_locked = is_locked
                update_fields.append('is_rating_locked')
            if update_fields:
                profile.save(update_fields=update_fields)

    # --- NEW: THE PINNED/SELECTED BADGE ---
    @display(description=_("Pin Status"))
    def selection_badge(self, obj):
        """Displays a shiny visual badge if the user is pinned to the top of the feed."""
        if obj.is_selected:
            return format_html('<span style="background: #fef08a; color: #854d0e; padding: 4px 8px; border-radius: 6px; font-size: 11px; font-weight: bold; border: 1px solid #facc15;">🏆 PINNED</span>')
        return format_html('<span style="background: #f3f4f6; color: #6b7280; padding: 4px 8px; border-radius: 6px; font-size: 11px; font-weight: bold; border: 1px solid #e5e7eb;">Normal</span>')


    # --- THE BANNED/VISIBLE BADGE ---
    @display(description=_("Network Status"))
    def visibility_badge(self, obj):
        """Displays a loud visual badge so the Admin knows instantly if they are banned."""
        if obj.is_nexus_visible:
            return format_html('<span style="background: #dcfce7; color: #166534; padding: 4px 8px; border-radius: 6px; font-size: 11px; font-weight: bold; border: 1px solid #bbf7d0;">🟢 VISIBLE</span>')
        return format_html('<span style="background: #fee2e2; color: #991b1b; padding: 4px 8px; border-radius: 6px; font-size: 11px; font-weight: bold; border: 1px solid #fecaca;">🔴 BANNED</span>')

    # --- ARCHITECTURE DISPLAY ---
    @display(description=_("Owned Companies"))
    def display_companies(self, obj):
        memberships = obj.company_memberships.filter(is_active=True).select_related('company')
        if not memberships.exists():
            role_check = str(getattr(obj, 'role', '')).upper()
            if role_check == 'FOUNDER':
                return format_html('<span style="background: #fef08a; color: #854d0e; padding: 3px 8px; border-radius: 4px; font-size: 10px; font-weight: bold; border: 1px solid #facc15;">👑 FOUNDER</span>')
            return format_html('<span style="color: #6b7280; font-size: 11px; padding: 2px 6px; background: #f3f4f6; border-radius: 4px;">👤 Independent</span>')

        badges =[]
        for m in memberships:
            color = "#b8860b" if m.role == 'OWNER' else "#4f46e5"
            badges.append(f'<span style="background: {color}; color: white; padding: 2px 6px; border-radius: 4px; font-size: 10px; font-weight: bold; margin-right: 4px; white-space: nowrap;">{m.company.name}</span>')
        return format_html("".join(badges))

    @display(description=_("Profile Rating"))
    def user_rating_display(self, obj):
        profile = get_user_profile(obj)
        if profile:
            rating = profile.admin_rating
            is_locked = getattr(profile, 'is_rating_locked', False)
            stars = "⭐" * rating + "☆" * (5 - rating)
            lock_icon = ' <span title="Rating Locked">🔒</span>' if is_locked else ''
            return format_html('<span style="color: #ca8a04; font-size: 13px; font-weight: bold; white-space: nowrap;" title="Rating: {}/5">{}</span>{}', rating, stars, mark_safe(lock_icon))
        return format_html('<span style="color: #9ca3af; font-size: 11px;">No Profile</span>')

    @display(description=_("Public Profile URL"))
    def public_link(self, obj):
        url_path = obj.get_absolute_url()
        full_url = f"https://corelink.et{url_path}"
        btn_id = f"copy-btn-{obj.pk}"
        return format_html(
            '''
            <div style="display: flex; align-items: center; gap: 10px;">
                <a href="{}" target="_blank" style="font-family: monospace; font-size: 11px; color: #4f46e5; font-weight: bold;">{}</a>
                <button type="button" id="{}" onclick="copyToClipboard('{}', '{}')" style="cursor: pointer; background: #f1f5f9; border: 1px solid #e2e8f0; padding: 2px 8px; border-radius: 4px;">
                    <b id="text-{}" style="font-size: 10px;">COPY</b>
                </button>
            </div>
            ''', full_url, url_path, btn_id, full_url, btn_id, btn_id
        )

    @display(description=_("User Identity"))
    def display_header(self, obj):
        image_url = obj.avatar.url if obj.avatar else f"https://ui-avatars.com/api/?name={obj.full_name}&background=EBF4FF&color=7F9CF5"
        return format_html(
            '<div style="display: flex; align-items: center; gap: 12px;">'
            '<img src="{}" style="width: 40px; height: 40px; border-radius: 50%; object-fit: cover; border: 1px solid #eee;" />'
            '<div style="display: flex; flex-direction: column;">'
            '<span style="font-weight: 600; font-size: 14px;">{}</span>'
            '<span style="font-size: 12px; color: #6b7280;">{}</span>'
            '</div></div>', image_url, obj.full_name, obj.telegram_handle or obj.phone_number
        )

    # --- LOCKDOWN LOGIC ---
    def get_readonly_fields(self, request, obj=None):
        if not request.user.is_superuser:
            return['full_name', 'phone_number', 'telegram_handle', 'role', 'corelink_id', 'public_link', 'current_location', 'avatar', 'cover_image', 'is_active', 'is_staff', 'is_superuser', 'groups', 'user_permissions', 'date_joined', 'last_login', 'password']
        return self.readonly_fields

    def get_fieldsets(self, request, obj=None):
        fieldsets = super().get_fieldsets(request, obj)
        if not request.user.is_superuser:
            return[fs for fs in fieldsets if fs[0] == _("Identity & Role")]
        return fieldsets

    def has_delete_permission(self, request, obj=None):
        return request.user.is_superuser

    def get_inlines(self, request, obj=None):
        if not request.user.is_superuser:
            return [CompanyMemberInline]
        return self.inlines


# =========================================================
# 4. SECONDARY ADMINS
# =========================================================

@admin.register(ApplicationRequest)
class ApplicationRequestAdmin(SecurityAuditMixin, ModelAdmin):
    ordering = ('-created_at',)
    list_display =['user', 'role_type', 'status_badge', 'display_cv', 'created_at']
    list_filter = ['status', 'role_type', 'created_at']
    search_fields = ['user__full_name', 'user__phone_number']
    readonly_fields = ['submission_data']

    @display(description=_("Status"), label=True)
    def status_badge(self, obj):
        colors = {"PENDING": "warning", "APPROVED": "success", "REJECTED": "danger"}
        return obj.get_status_display(), colors.get(obj.status, "info")

    @display(description=_("CV Document"))
    def display_cv(self, obj):
        if obj.cv_file:
            return format_html('<a href="{}" target="_blank" style="color: #2563eb; font-weight: bold;">📄 View CV</a>', obj.cv_file.url)
        return mark_safe('<span style="color: #9ca3af; font-size: 11px;">No CV</span>')


@admin.register(CommunityContributor)
class CommunityContributorAdmin(SecurityAuditMixin, ModelAdmin):
    ordering = ('-created_at',)
    list_display =['full_name', 'telegram_username', 'contribution_area', 'contact_status_badge', 'created_at']
    list_filter =['is_contacted', 'created_at']
    search_fields = ['full_name', 'telegram_username', 'contribution_area']

    @display(description=_("Contact Status"), label=True)
    def contact_status_badge(self, obj):
        if obj.is_contacted:
            return "Contacted", "success"
        return "Waiting", "danger"


@admin.register(IDSequence)
class IDSequenceAdmin(ModelAdmin):
    list_display = ['prefix', 'year', 'last_number']


@admin.register(StaffUser)
class StaffUserAdmin(SecurityAuditMixin, ModelAdmin):
    form = StaffUserForm
    list_display =['display_header', 'phone_number', 'is_active', 'is_superuser']

    def get_queryset(self, request):
        return super().get_queryset(request).filter(is_staff=True)

    @display(description=_("Staff Member"))
    def display_header(self, obj):
        image_url = obj.avatar.url if obj.avatar else f"https://ui-avatars.com/api/?name={obj.full_name}"
        return format_html(
            '<div style="display: flex; align-items: center; gap: 10px;">'
            '<img src="{}" style="width: 32px; height: 32px; border-radius: 50%; object-fit: cover;" />'
            '<b>{}</b></div>', image_url, obj.full_name
        )