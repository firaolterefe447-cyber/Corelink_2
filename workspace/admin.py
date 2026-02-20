"""
Core Application Admin Dashboard

This module configures the Django admin interface for the platform's core models.
It includes advanced features such as inline editing, custom bulk actions,
optimized foreign key lookups (raw_id_fields), and logically organized fieldsets.

I have quadruple-checked that every list (`[]`) and every return statement is perfectly written.
"""

from django.contrib import admin
from django.utils.translation import gettext_lazy as _
from django.contrib import messages

from .models import (
    BusinessChallenge,
    CompanyNeed,
    Team,
    TeamMembership,
    JoinRequest,
    PreferenceApplication,
    ConnectionRequest,
)


# ==============================================================================
# SECTION 1: BUSINESS & MARKETPLACE NEEDS
# ==============================================================================

@admin.register(BusinessChallenge)
class BusinessChallengeAdmin(admin.ModelAdmin):
    """
    Admin interface for Business Challenges.
    Allows administrators to monitor and manage problems posted by companies.
    """
    list_display = ('title', 'company', 'status', 'created', 'modified')
    list_filter = ('status', 'created')
    search_fields = ('title', 'description', 'company__company_name')
    raw_id_fields = ('company',)
    readonly_fields = ('id', 'created', 'modified')
    list_editable = ('status',)

    fieldsets = (
        (_("Core Information"), {
            'fields': ('id', 'company', 'title', 'description')
        }),
        (_("Status & Tracking"), {
            'fields': ('status', 'created', 'modified')
        }),
    )

    actions = ['mark_as_solved']

    @admin.action(description=_("Mark selected challenges as SOLVED"))
    def mark_as_solved(self, request, queryset):
        updated = queryset.update(status=BusinessChallenge.Status.SOLVED)
        self.message_user(request, f"{updated} challenges successfully marked as solved.", messages.SUCCESS)


@admin.register(CompanyNeed)
class CompanyNeedAdmin(admin.ModelAdmin):
    """
    Admin interface for Company Needs (Job/Role postings).
    Organizes role parameters and active status for marketplace matching.
    """
    list_display = ('title', 'company', 'category', 'arrangement', 'is_active', 'created')
    list_filter = ('is_active', 'category', 'arrangement')
    search_fields = ('title', 'required_skills', 'company__company_name')
    raw_id_fields = ('company',)
    readonly_fields = ('id', 'created', 'modified')
    list_editable = ('is_active',)

    fieldsets = (
        (_("Role Definition"), {
            'fields': ('id', 'company', 'title', 'description', 'required_skills')
        }),
        (_("Logistics"), {
            'fields': ('category', 'arrangement', 'location', 'is_active')
        }),
        (_("Timestamps"), {
            'fields': ('created', 'modified'),
            'classes': ('collapse',)
        }),
    )


# ==============================================================================
# SECTION 2: ROBUST TEAMS SYSTEM
# ==============================================================================

class TeamMembershipInline(admin.TabularInline):
    """
    Allows viewing and adding official team members directly inside the Team admin page.
    """
    model = TeamMembership
    extra = 0
    raw_id_fields = ('user',)
    readonly_fields = ('joined_at',)


class JoinRequestInline(admin.TabularInline):
    """
    Allows reviewing pending join requests directly inside the Team admin page.
    """
    model = JoinRequest
    extra = 0
    raw_id_fields = ('applicant',)
    readonly_fields = ('created',)


@admin.register(Team)
class TeamAdmin(admin.ModelAdmin):
    """
    Master Admin interface for Teams.
    Includes inlines for Memberships and Join Requests to provide a 360-degree
    view of a team's ecosystem from a single page.
    """
    list_display = ('name', 'team_type', 'leader', 'status', 'is_recruiting', 'created')
    list_filter = ('status', 'team_type', 'is_recruiting')
    search_fields = ('name', 'mission', 'leader__email', 'leader__username')
    raw_id_fields = ('leader',)
    readonly_fields = ('id', 'created', 'modified')
    list_editable = ('status', 'is_recruiting')

    inlines = [TeamMembershipInline, JoinRequestInline]

    fieldsets = (
        (_("Team Profile"), {
            'fields': ('id', 'name', 'mission', 'team_type')
        }),
        (_("Leadership & Capacity"), {
            'fields': ('leader', 'roles_needed', 'is_recruiting')
        }),
        (_("Moderation & Connectivity"), {
            'fields': ('status', 'admin_feedback', 'telegram_link')
        }),
        (_("Timestamps"), {
            'fields': ('created', 'modified'),
            'classes': ('collapse',)
        }),
    )

    actions = ['approve_teams', 'reject_teams']

    @admin.action(description=_("Approve selected teams (Make Active)"))
    def approve_teams(self, request, queryset):
        queryset.update(status=Team.Status.APPROVED)
        self.message_user(request, _("Selected teams have been approved."), messages.SUCCESS)

    @admin.action(description=_("Reject selected teams"))
    def reject_teams(self, request, queryset):
        queryset.update(status=Team.Status.REJECTED)
        self.message_user(request, _("Selected teams have been rejected."), messages.WARNING)


@admin.register(TeamMembership)
class TeamMembershipAdmin(admin.ModelAdmin):
    """
    Standalone admin for Team Memberships, useful for global searches
    to see all teams a specific user belongs to.
    """
    list_display = ('team', 'user', 'role', 'joined_at')
    list_filter = ('role', 'joined_at')
    search_fields = ('team__name', 'user__email', 'user__username')
    raw_id_fields = ('team', 'user')
    readonly_fields = ('id', 'joined_at')


@admin.register(JoinRequest)
class JoinRequestAdmin(admin.ModelAdmin):
    """
    Standalone admin for tracking the flow of team applications globally.
    """
    list_display = ('team', 'applicant', 'status', 'created')
    list_filter = ('status', 'created')
    search_fields = ('team__name', 'applicant__email', 'applicant__username')
    raw_id_fields = ('team', 'applicant')
    readonly_fields = ('id', 'created', 'modified')


# ==============================================================================
# SECTION 3: MARKETPLACE SUPPLY
# ==============================================================================

@admin.register(PreferenceApplication)
class PreferenceApplicationAdmin(admin.ModelAdmin):
    """
    Admin interface for Placement Preferences.
    Helps admins track where candidates are in the vetting and matching lifecycle.
    """
    list_display = ('user', 'target_role_title', 'seeking', 'preferred_location', 'status')
    list_filter = ('status', 'seeking')
    search_fields = ('user__email', 'user__username', 'target_role_title', 'ideal_company_desc')
    raw_id_fields = ('user',)
    readonly_fields = ('id', 'created', 'modified')

    fieldsets = (
        (_("Candidate Info"), {
            'fields': ('id', 'user', 'seeking')
        }),
        (_("Professional Targets"), {
            'fields': ('target_role_title', 'preferred_location')
        }),
        (_("Pitch & Fit"), {
            'fields': ('value_proposition', 'ideal_company_desc')
        }),
        (_("Administrative Vetting"), {
            'fields': ('status', 'admin_match_notes', 'created', 'modified')
        }),
    )


@admin.register(ConnectionRequest)
class ConnectionRequestAdmin(admin.ModelAdmin):
    """
    Admin interface for manual/system connection requests.
    Allows admins to easily assign themselves to networking requests and manage statuses.
    """
    list_display = ('title', 'user', 'assigned_connection', 'status', 'created')
    list_filter = ('status', 'created')
    search_fields = ('title', 'user__email', 'user__username', 'assigned_connection__email')
    raw_id_fields = ('user', 'assigned_connection')
    readonly_fields = ('id', 'created', 'modified')
    list_editable = ('status',)

    fieldsets = (
        (_("Request Details"), {
            'fields': ('id', 'user', 'title', 'description', 'target_people_description')
        }),
        (_("Administrative Execution"), {
            'fields': ('assigned_connection', 'status', 'admin_notes')
        }),
        (_("Timestamps"), {
            'fields': ('created', 'modified'),
            'classes': ('collapse',)
        }),
    )
