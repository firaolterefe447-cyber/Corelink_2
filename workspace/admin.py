from django.contrib import admin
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
# INLINES (For displaying related data inside another model's admin page)
# ==============================================================================

class TeamMembershipInline(admin.TabularInline):
    model = TeamMembership
    extra = 0
    # FIX: Replaced 'joined_at' with 'created_at'
    readonly_fields = ('created_at',)
    fields = ('user', 'role', 'created_at')


class JoinRequestInline(admin.TabularInline):
    model = JoinRequest
    extra = 0
    # FIX: Replaced 'created' with 'created_at'
    readonly_fields = ('created_at',)
    fields = ('applicant', 'status', 'created_at')


# ==============================================================================
# MAIN ADMIN CLASSES
# ==============================================================================

@admin.register(Team)
class TeamAdmin(admin.ModelAdmin):
    # FIX: Replaced 'created' with 'created_at' in list_display
    list_display = ('name', 'team_type', 'leader', 'status', 'is_recruiting', 'created_at')
    list_filter = ('status', 'team_type', 'is_recruiting')
    search_fields = ('name', 'mission', 'leader__username', 'leader__email')
    # FIX: Replaced 'created', 'modified' with 'created_at', 'updated_at'
    readonly_fields = ('created_at', 'updated_at')
    inlines = [TeamMembershipInline, JoinRequestInline]
    list_editable = ('status', 'is_recruiting')


@admin.register(TeamMembership)
class TeamMembershipAdmin(admin.ModelAdmin):
    # FIX: Replaced 'joined_at' with 'created_at'
    list_display = ('user', 'team', 'role', 'created_at')
    # FIX: Replaced 'joined_at' with 'created_at'
    list_filter = ('role', 'created_at')
    search_fields = ('user__username', 'user__email', 'team__name')
    # FIX: Replaced 'joined_at', 'modified' with 'created_at', 'updated_at'
    readonly_fields = ('created_at', 'updated_at')


@admin.register(JoinRequest)
class JoinRequestAdmin(admin.ModelAdmin):
    list_display = ('applicant', 'team', 'status', 'created_at')
    list_filter = ('status', 'created_at')
    search_fields = ('applicant__username', 'team__name')
    readonly_fields = ('created_at', 'updated_at')
    list_editable = ('status',)


@admin.register(PreferenceApplication)
class PreferenceApplicationAdmin(admin.ModelAdmin):
    list_display = ('user', 'target_role_title', 'seeking', 'status', 'created_at')
    list_filter = ('status', 'seeking', 'created_at')
    search_fields = ('user__username', 'user__email', 'target_role_title')
    # FIX: Replaced 'created', 'modified' with 'created_at', 'updated_at'
    readonly_fields = ('created_at', 'updated_at')
    list_editable = ('status',)


@admin.register(BusinessChallenge)
class BusinessChallengeAdmin(admin.ModelAdmin):
    list_display = ('title', 'company', 'status', 'created_at')
    list_filter = ('status', 'created_at')
    search_fields = ('title', 'company__name')
    readonly_fields = ('created_at', 'updated_at')
    list_editable = ('status',)


@admin.register(CompanyNeed)
class CompanyNeedAdmin(admin.ModelAdmin):
    list_display = ('title', 'company', 'category', 'arrangement', 'is_active', 'created_at')
    list_filter = ('category', 'arrangement', 'is_active', 'created_at')
    search_fields = ('title', 'company__name')
    readonly_fields = ('created_at', 'updated_at')
    list_editable = ('is_active',)


@admin.register(ConnectionRequest)
class ConnectionRequestAdmin(admin.ModelAdmin):
    list_display = ('title', 'user', 'status', 'assigned_connection', 'created_at')
    list_filter = ('status', 'created_at')
    search_fields = ('title', 'user__username', 'assigned_connection__username')
    readonly_fields = ('created_at', 'updated_at')
    list_editable = ('status',)


from django.contrib import admin
from .models import CompanyMessageToAdmin


@admin.register(CompanyMessageToAdmin)
class CompanyMessageAdmin(admin.ModelAdmin):
    list_display = ('title', 'company', 'founder', 'status', 'created_at')
    list_filter = ('status', 'created_at')
    search_fields = ('title', 'company__name', 'founder__email')
    readonly_fields = ('id', 'created_at', 'updated_at')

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