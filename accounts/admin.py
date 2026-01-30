from django.contrib import admin
from django.contrib.auth.admin import UserAdmin as BaseUserAdmin
from unfold.admin import ModelAdmin, TabularInline  # Use unfold's TabularInline
from django.utils.html import format_html
from .models import (
    CustomUser, UniversalSocialLink, UniversalContactMethod,
    IDSequence, ApplicationRequest, CommunityContributor
)


# --- INLINES ---

class SocialLinkInline(TabularInline):  # Changed to unfold TabularInline
    model = UniversalSocialLink
    extra = 0
    tab = True


class ContactMethodInline(TabularInline):  # Changed to unfold TabularInline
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


# --- USER ADMIN ---

@admin.register(CustomUser)
class UserAdmin(BaseUserAdmin, ModelAdmin):
    list_display = ['phone_number', 'full_name', 'role', 'telegram_handle', 'is_staff', 'is_verified',
                    'current_location']
    list_filter = ['role', 'is_verified', 'is_staff', 'current_location']
    search_fields = ['phone_number', 'full_name', 'telegram_handle', 'corelink_id']
    ordering = ['phone_number']

    # Combined your existing inlines with the new Application Inline
    inlines = [ContactMethodInline, SocialLinkInline, ApplicationRequestInline]

    fieldsets = (
        (None, {'fields': ('phone_number', 'password')}),
        ('Identity', {'fields': (
            'full_name', 'telegram_handle', 'role', 'corelink_id',
            'current_location', 'avatar', 'cover_image', 'is_verified'
        )}),
        ('Permissions', {'fields': ('is_active', 'is_staff', 'is_superuser')}),
    )


# --- NEW MODELS REGISTRATION ---

@admin.register(ApplicationRequest)
class ApplicationRequestAdmin(ModelAdmin):
    list_display = ['user', 'role_type', 'status', 'display_cv', 'created_at']
    list_filter = ['status', 'role_type']
    search_fields = ['user__full_name', 'user__phone_number']
    readonly_fields = ['submission_data']

    def display_cv(self, obj):
        if obj.cv_file:
            return format_html('<a href="{}" target="_blank">📄 View CV</a>', obj.cv_file.url)
        return "No CV"

    display_cv.short_description = "CV / Evidence"


@admin.register(CommunityContributor)
class CommunityContributorAdmin(ModelAdmin):
    list_display = ['full_name', 'telegram_username', 'contribution_area', 'is_contacted', 'created_at']
    list_filter = ['is_contacted']
    search_fields = ['full_name', 'telegram_username', 'contribution_area']
    list_editable = ['is_contacted']  # Toggle directly from the list


@admin.register(IDSequence)
class IDSequenceAdmin(ModelAdmin):
    list_display = ['prefix', 'year', 'last_number']