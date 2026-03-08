"""
Workspace Admin Interface
Provides a high-level, magical UX for managing teams, marketplaces, and user connections.
"""

from django.contrib import admin
from django.utils.html import format_html
from django.urls import reverse

from .models import (
    BusinessChallenge,
    CompanyNeed,
    Team,
    TeamMembership,
    JoinRequest,
    PreferenceApplication,
    ConnectionRequest,
    CompanyMessageToAdmin
)


# ==============================================================================
# INLINES (For clean relational data management)
# ==============================================================================

class TeamMembershipInline(admin.TabularInline):
    model = TeamMembership
    extra = 0
    readonly_fields = ('created_at',)
    fields = ('user', 'role', 'created_at')
    raw_id_fields = ('user',)
    classes = ('collapse',)  # Keeps the team page clean


class JoinRequestInline(admin.TabularInline):
    model = JoinRequest
    extra = 0
    readonly_fields = ('created_at',)
    fields = ('applicant', 'status', 'created_at')
    raw_id_fields = ('applicant',)
    classes = ('collapse',)


# ==============================================================================
# MAIN ADMIN CLASSES
# ==============================================================================

@admin.register(Team)
class TeamAdmin(admin.ModelAdmin):
    # 1. List View UX
    list_display = (
        'name', 'view_live_page', 'team_type', 'leader',
        'status', 'is_recruiting', 'created_at'
    )
    list_display_links = ('name',)
    list_editable = ('status', 'is_recruiting')
    list_filter = ('status', 'team_type', 'is_recruiting', 'created_at')
    search_fields = ('name', 'slug', 'mission', 'leader__username', 'leader__email')

    # 2. Performance & Usability
    list_select_related = ('leader',)
    raw_id_fields = ('leader',)
    radio_fields = {'status': admin.HORIZONTAL, 'team_type': admin.HORIZONTAL}
    readonly_fields = ('slug', 'created_at', 'updated_at')
    inlines = [TeamMembershipInline, JoinRequestInline]

    # 3. Form Page UX (The "Magic" Layout)
    fieldsets = (
        ('Team Identity', {
            'fields': ('name', 'slug', 'team_type', 'leader')
        }),
        ('Content & Mission', {
            'fields': ('mission', 'roles_needed', 'telegram_link')
        }),
        ('Admin Control Hub', {
            'fields': ('status', 'is_recruiting', 'admin_feedback'),
            'description': "Manage team visibility, recruitment status, and leave internal feedback."
        }),
        ('System Metadata', {
            'fields': ('created_at', 'updated_at'),
            'classes': ('collapse',)
        }),
    )

    # 4. Custom Visual Actions
    def view_live_page(self, obj):
        """Creates a beautiful clickable button in the admin list view to see the slug/page."""
        if obj.slug:
            url = obj.get_absolute_url()
            return format_html(
                '<a href="{}" target="_blank" style="'
                'background-color: #2563eb; color: white; padding: 5px 12px; '
                'border-radius: 6px; text-decoration: none; font-weight: bold; '
                'font-size: 12px; transition: background 0.3s;">'
                '🌍 View Page</a>', url
            )
        return format_html('<span style="color: red;">No Slug</span>')

    view_live_page.short_description = "Live Link"


@admin.register(TeamMembership)
class TeamMembershipAdmin(admin.ModelAdmin):
    list_display = ('user', 'team', 'role', 'created_at')
    list_filter = ('role', 'created_at')
    search_fields = ('user__username', 'user__email', 'team__name')
    readonly_fields = ('created_at', 'updated_at')
    raw_id_fields = ('user', 'team')


@admin.register(JoinRequest)
class JoinRequestAdmin(admin.ModelAdmin):
    list_display = ('applicant', 'team', 'status', 'created_at')
    list_filter = ('status', 'created_at')
    search_fields = ('applicant__username', 'applicant__email', 'team__name')
    readonly_fields = ('created_at', 'updated_at')
    list_editable = ('status',)
    raw_id_fields = ('applicant', 'team')
    radio_fields = {'status': admin.HORIZONTAL}


@admin.register(PreferenceApplication)
class PreferenceApplicationAdmin(admin.ModelAdmin):
    list_display = ('user', 'target_role_title', 'seeking', 'status', 'created_at')
    list_filter = ('status', 'seeking', 'created_at')
    search_fields = ('user__username', 'user__email', 'target_role_title')
    readonly_fields = ('created_at', 'updated_at')
    list_editable = ('status',)
    raw_id_fields = ('user',)
    radio_fields = {'status': admin.HORIZONTAL, 'seeking': admin.HORIZONTAL}

    fieldsets = (
        ('Applicant Details', {
            'fields': ('user', 'target_role_title', 'seeking', 'preferred_location')
        }),
        ('Application Content', {
            'fields': ('ideal_company_desc', 'value_proposition')
        }),
        ('Admin Matchmaking', {
            'fields': ('status', 'admin_match_notes'),
            'description': "Use this section to track your hunting and placement progress."
        }),
        ('System Metadata', {
            'fields': ('created_at', 'updated_at'),
            'classes': ('collapse',)
        }),
    )


@admin.register(BusinessChallenge)
class BusinessChallengeAdmin(admin.ModelAdmin):
    list_display = ('title', 'company', 'status', 'created_at')
    list_filter = ('status', 'created_at')
    search_fields = ('title', 'company__name')
    readonly_fields = ('created_at', 'updated_at')
    list_editable = ('status',)
    raw_id_fields = ('company',)
    radio_fields = {'status': admin.HORIZONTAL}


@admin.register(CompanyNeed)
class CompanyNeedAdmin(admin.ModelAdmin):
    list_display = ('title', 'company', 'category', 'arrangement', 'is_active', 'created_at')
    list_filter = ('category', 'arrangement', 'is_active', 'created_at')
    search_fields = ('title', 'company__name')
    readonly_fields = ('created_at', 'updated_at')
    list_editable = ('is_active',)
    raw_id_fields = ('company',)
    radio_fields = {'category': admin.HORIZONTAL, 'arrangement': admin.HORIZONTAL}


@admin.register(ConnectionRequest)
class ConnectionRequestAdmin(admin.ModelAdmin):
    list_display = ('title', 'user', 'status', 'assigned_connection', 'created_at')
    list_filter = ('status', 'created_at')
    search_fields = ('title', 'user__username', 'assigned_connection__username')
    readonly_fields = ('created_at', 'updated_at')
    list_editable = ('status',)
    raw_id_fields = ('user', 'assigned_connection')
    radio_fields = {'status': admin.HORIZONTAL}


@admin.register(CompanyMessageToAdmin)
class CompanyMessageAdmin(admin.ModelAdmin):
    list_display = ('title', 'company', 'founder', 'status', 'created_at')
    list_filter = ('status', 'created_at')
    search_fields = ('title', 'company__name', 'founder__email')
    readonly_fields = ('id', 'created_at', 'updated_at')
    raw_id_fields = ('company', 'founder', 'assigned_admin')
    radio_fields = {'status': admin.HORIZONTAL}

    fieldsets = (
        ('The Request', {
            'fields': ('company', 'founder', 'title', 'description')
        }),
        ('Admin Action Hub', {
            'fields': ('status', 'assigned_admin', 'admin_notes'),
            'description': "Update the status and leave internal notes here. Founders do not see admin notes."
        }),
        ('System Metadata', {
            'fields': ('id', 'created_at', 'updated_at'),
            'classes': ('collapse',)
        }),
    )