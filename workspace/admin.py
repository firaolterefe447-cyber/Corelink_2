from django.contrib import admin
from django.utils.translation import gettext_lazy as _
from .models import (
    BusinessChallenge,
    CompanyNeed,
    Team,
    TeamMembership,
    PreferenceApplication,
    ConnectionRequest
)


# ==============================================================================
# 1. FOUNDER/BUSINESS ENTITIES
# ==============================================================================

@admin.register(BusinessChallenge)
class BusinessChallengeAdmin(admin.ModelAdmin):
    list_display = ('title', 'get_company_name', 'status', 'created', 'modified')
    list_filter = ('status', 'created')
    search_fields = ('title', 'description', 'company__company_name', 'company__user__phone_number')
    readonly_fields = ('created', 'modified')
    list_per_page = 20

    def get_company_name(self, obj):
        return obj.company.company_name

    get_company_name.short_description = 'Company'
    get_company_name.admin_order_field = 'company__company_name'


@admin.register(CompanyNeed)
class CompanyNeedAdmin(admin.ModelAdmin):
    list_display = ('title', 'get_company_name', 'category', 'arrangement', 'location', 'is_active', 'created')
    list_filter = ('is_active', 'category', 'arrangement', 'created')
    search_fields = ('title', 'description', 'required_skills', 'company__company_name')
    readonly_fields = ('created', 'modified')
    actions = ['mark_as_active', 'mark_as_inactive']

    fieldsets = (
        ('Role Details', {
            'fields': ('company', 'title', 'description', 'category', 'required_skills')
        }),
        ('Logistics', {
            'fields': ('arrangement', 'location', 'is_active')
        }),
        ('Timestamps', {
            'fields': ('created', 'modified'),
            'classes': ('collapse',),
        }),
    )

    def get_company_name(self, obj):
        return obj.company.company_name

    get_company_name.short_description = 'Company'

    @admin.action(description="Mark selected needs as Active")
    def mark_as_active(self, request, queryset):
        queryset.update(is_active=True)

    @admin.action(description="Mark selected needs as Inactive")
    def mark_as_inactive(self, request, queryset):
        queryset.update(is_active=False)


# ==============================================================================
# 2. TEAMS MANAGEMENT
# ==============================================================================

class TeamMembershipInline(admin.TabularInline):
    model = TeamMembership
    extra = 1
    autocomplete_fields = ['user']
    classes = ['collapse']


@admin.register(Team)
class TeamAdmin(admin.ModelAdmin):
    list_display = ('name', 'creator', 'type', 'is_recruiting', 'member_count', 'created')
    list_filter = ('type', 'is_recruiting', 'created')
    search_fields = ('name', 'mission', 'creator__full_name', 'creator__phone_number')
    inlines = [TeamMembershipInline]
    autocomplete_fields = ['creator']
    readonly_fields = ('created', 'modified')

    def member_count(self, obj):
        return obj.members.count()

    member_count.short_description = 'Members'


@admin.register(TeamMembership)
class TeamMembershipAdmin(admin.ModelAdmin):
    """
    Registered separately for auditing purposes (e.g., seeing all roles across all teams).
    """
    list_display = ('user', 'team', 'role', 'category', 'created')
    list_filter = ('category', 'created')
    search_fields = ('user__full_name', 'team__name', 'role')
    autocomplete_fields = ['user', 'team']


# ==============================================================================
# 3. MARKETPLACE & OPERATIONS (The "Back Office")
# ==============================================================================

@admin.register(PreferenceApplication)
class PreferenceApplicationAdmin(admin.ModelAdmin):
    """
    Crucial for Admins to match Talent (Visionaries/Experts) to gigs.
    """
    list_display = ('user', 'target_role_title', 'seeking', 'status', 'preferred_location', 'available_from')
    list_filter = ('status', 'seeking', 'created', 'available_from')
    search_fields = ('user__full_name', 'user__phone_number', 'user__corelink_id', 'target_role_title',
                     'value_proposition')
    date_hierarchy = 'created'
    readonly_fields = ('created', 'modified')

    # Organize fields to separate User Input from Admin Work
    fieldsets = (
        ('Candidate Info', {
            'fields': ('user', 'target_role_title', 'seeking', 'available_from', 'preferred_location')
        }),
        ('Pitch & Details', {
            'fields': ('value_proposition', 'ideal_company_desc', 'min_pay_expectation'),
            'classes': ('collapse',),
        }),
        ('Internal Operations', {
            'fields': ('status', 'admin_match_notes'),
            'description': "Use these fields to track the vetting and placement process."
        }),
        ('Timestamps', {
            'fields': ('created', 'modified'),
            'classes': ('collapse',),
        }),
    )


@admin.register(ConnectionRequest)
class ConnectionRequestAdmin(admin.ModelAdmin):
    """
    Crucial for managing Introductions.
    """
    list_display = ('title', 'user', 'status', 'assigned_connection', 'created')
    list_filter = ('status', 'created')
    search_fields = ('title', 'user__full_name', 'user__phone_number', 'description', 'target_people_description')
    autocomplete_fields = ['user', 'assigned_connection']
    readonly_fields = ('created', 'modified')
    date_hierarchy = 'created'

    fieldsets = (
        ('Request Details', {
            'fields': ('user', 'title', 'target_people_description', 'description')
        }),
        ('Admin Action', {
            'fields': ('status', 'assigned_connection', 'admin_notes'),
            'description': "If status is CONNECTED, ensure 'Assigned Connection' is filled."
        }),
        ('Timestamps', {
            'fields': ('created', 'modified'),
            'classes': ('collapse',),
        }),
    )