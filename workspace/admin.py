from django.contrib import admin
from django.utils.html import format_html
from django.utils.translation import gettext_lazy as _

from .models import (
    BusinessChallenge,
    CompanyNeed,
    Team,
    TeamMembership,
    JoinRequest,
    PreferenceApplication,
    ConnectionRequest
)


# ==============================================================================
# SECTION 1: BUSINESS & MARKETPLACE NEEDS ADMIN
# ==============================================================================

@admin.register(BusinessChallenge)
class BusinessChallengeAdmin(admin.ModelAdmin):
    list_display = ('title', 'company', 'status_badge', 'created')
    list_filter = ('status', 'created', 'modified')
    search_fields = ('title', 'description', 'company__company_name', 'company__user__email')
    raw_id_fields = ('company',)
    readonly_fields = ('id', 'created', 'modified')

    fieldsets = (
        ('Challenge Details', {
            'fields': ('id', 'company', 'title', 'description')
        }),
        ('Status', {
            'fields': ('status',),
        }),
        ('Timestamps', {
            'fields': ('created', 'modified'),
            'classes': ('collapse',)
        }),
    )

    def status_badge(self, obj):
        colors = {'OPEN': 'green', 'SOLVED': 'gray'}
        color = colors.get(obj.status, 'black')
        return format_html('<span style="color: {}; font-weight: bold;">{}</span>', color, obj.get_status_display())

    status_badge.short_description = 'Status'


@admin.register(CompanyNeed)
class CompanyNeedAdmin(admin.ModelAdmin):
    list_display = ('title', 'company', 'category', 'arrangement', 'is_active_badge', 'created')
    list_filter = ('is_active', 'category', 'arrangement', 'created')
    search_fields = ('title', 'description', 'required_skills', 'company__company_name')
    raw_id_fields = ('company',)
    readonly_fields = ('id', 'created', 'modified')

    fieldsets = (
        ('Need Details', {
            'fields': ('id', 'company', 'title', 'description', 'required_skills')
        }),
        ('Logistics', {
            'fields': ('category', 'arrangement', 'location', 'is_active')
        }),
        ('Timestamps', {
            'fields': ('created', 'modified'),
            'classes': ('collapse',)
        }),
    )

    def is_active_badge(self, obj):
        if obj.is_active:
            return format_html('<span style="color: green; font-weight: bold;">✔ Active</span>')
        return format_html('<span style="color: red; font-weight: bold;">✖ Inactive</span>')

    is_active_badge.short_description = 'Active Status'


# ==============================================================================
# SECTION 2: TEAMS ADMIN (WITH INLINES)
# ==============================================================================

class TeamMembershipInline(admin.TabularInline):
    model = TeamMembership
    extra = 0
    raw_id_fields = ('user',)
    readonly_fields = ('joined_at',)


class JoinRequestInline(admin.TabularInline):
    model = JoinRequest
    extra = 0
    raw_id_fields = ('applicant',)
    readonly_fields = ('created',)


@admin.register(Team)
class TeamAdmin(admin.ModelAdmin):
    list_display = ('name', 'team_type', 'leader', 'status_badge', 'recruiting_badge', 'created')
    list_filter = ('status', 'team_type', 'is_recruiting', 'created')
    search_fields = ('name', 'mission', 'roles_needed', 'leader__email', 'leader__username')
    raw_id_fields = ('leader',)
    readonly_fields = ('id', 'created', 'modified')

    # Properly assigned values!
    inlines = [TeamMembershipInline, JoinRequestInline]
    actions = ['approve_teams', 'reject_teams']

    fieldsets = (
        ('Core Info', {
            'fields': ('id', 'name', 'mission', 'team_type', 'leader')
        }),
        ('Recruitment & Comms', {
            'fields': ('roles_needed', 'is_recruiting', 'telegram_link')
        }),
        ('Admin Control', {
            'fields': ('status', 'admin_feedback')
        }),
        ('Timestamps', {
            'fields': ('created', 'modified'),
            'classes': ('collapse',)
        }),
    )

    def status_badge(self, obj):
        colors = {
            'PENDING': 'orange',
            'APPROVED': 'green',
            'REJECTED': 'red',
            'ARCHIVED': 'gray'
        }
        color = colors.get(obj.status, 'black')
        return format_html('<span style="color: {}; font-weight: bold;">{}</span>', color, obj.get_status_display())

    status_badge.short_description = 'Status'

    def recruiting_badge(self, obj):
        return format_html('🟢 Yes') if obj.is_recruiting else format_html('🔴 No')

    recruiting_badge.short_description = 'Accepting Members'

    @admin.action(description='✅ Bulk Approve selected Teams')
    def approve_teams(self, request, queryset):
        updated = queryset.update(status=Team.Status.APPROVED)
        self.message_user(request, f'{updated} teams successfully approved.')

    @admin.action(description='❌ Bulk Reject selected Teams')
    def reject_teams(self, request, queryset):
        updated = queryset.update(status=Team.Status.REJECTED)
        self.message_user(request, f'{updated} teams successfully rejected.')


# We also register JoinRequest individually in case admin wants to search all requests globally
@admin.register(JoinRequest)
class JoinRequestAdmin(admin.ModelAdmin):
    list_display = ('applicant', 'team', 'status_badge', 'created')
    list_filter = ('status', 'created')
    search_fields = ('applicant__email', 'applicant__username', 'team__name', 'narrative')
    raw_id_fields = ('team', 'applicant')
    readonly_fields = ('id', 'created', 'modified')

    def status_badge(self, obj):
        colors = {'PENDING': 'orange', 'APPROVED': 'green', 'REJECTED': 'red'}
        return format_html('<span style="color: {}; font-weight: bold;">{}</span>', colors.get(obj.status, 'black'),
                           obj.get_status_display())

    status_badge.short_description = 'Status'


# ==============================================================================
# SECTION 3: MARKETPLACE SUPPLY ADMIN
# ==============================================================================

@admin.register(PreferenceApplication)
class PreferenceApplicationAdmin(admin.ModelAdmin):
    list_display = ('user', 'target_role_title', 'seeking', 'status_badge', 'available_from')
    list_filter = ('status', 'seeking', 'available_from', 'created')
    search_fields = ('user__email', 'user__username', 'target_role_title', 'ideal_company_desc', 'value_proposition')
    raw_id_fields = ('user',)
    readonly_fields = ('id', 'created', 'modified')

    fieldsets = (
        ('Applicant Details', {
            'fields': ('id', 'user', 'target_role_title', 'seeking', 'preferred_location')
        }),
        ('Pitch & Expectations', {
            'fields': ('available_from', 'ideal_company_desc', 'min_pay_expectation', 'value_proposition')
        }),
        ('Admin Vetting', {
            'fields': ('status', 'admin_match_notes')
        }),
        ('Timestamps', {
            'fields': ('created', 'modified'),
            'classes': ('collapse',)
        }),
    )

    def status_badge(self, obj):
        colors = {
            'SUBMITTED': 'orange',
            'VETTING': 'blue',
            'HUNTING': 'purple',
            'PLACED': 'green',
            'ARCHIVED': 'gray'
        }
        color = colors.get(obj.status, 'black')
        return format_html('<span style="color: {}; font-weight: bold;">{}</span>', color, obj.get_status_display())

    status_badge.short_description = 'Status'


@admin.register(ConnectionRequest)
class ConnectionRequestAdmin(admin.ModelAdmin):
    list_display = ('title', 'user', 'status_badge', 'assigned_connection', 'created')
    list_filter = ('status', 'created')
    search_fields = ('title', 'user__email', 'user__username', 'description', 'target_people_description',
                     'admin_notes')
    raw_id_fields = ('user', 'assigned_connection')
    readonly_fields = ('id', 'created', 'modified')

    fieldsets = (
        ('Request Details', {
            'fields': ('id', 'user', 'title', 'description', 'target_people_description')
        }),
        ('Resolution', {
            'fields': ('status', 'assigned_connection', 'admin_notes')
        }),
        ('Timestamps', {
            'fields': ('created', 'modified'),
            'classes': ('collapse',)
        }),
    )

    def status_badge(self, obj):
        colors = {
            'APPLIED': 'orange',
            'REVIEWING': 'blue',
            'MATCHING': 'purple',
            'CONNECTED': 'green',
            'REJECTED': 'red',
            'CLOSED': 'gray'
        }
        color = colors.get(obj.status, 'black')
        return format_html('<span style="color: {}; font-weight: bold;">{}</span>', color, obj.get_status_display())

    status_badge.short_description = 'Status'
