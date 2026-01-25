from django.contrib import admin
from unfold.admin import ModelAdmin
from .models import AchievementClaim, FamilyUnit, FamilyMembership, AuditLog

@admin.register(AchievementClaim)
class AchievementClaimAdmin(ModelAdmin):
    list_display = ['user', 'title', 'status', 'created_at']
    list_filter = ['status']
    actions = ['approve_claims']

    def approve_claims(self, request, queryset):
        queryset.update(status='APPROVED')
        # Logic to auto-increment stars would go here later
    approve_claims.short_description = "Approve Selected Claims"

class FamilyMemberInline(admin.TabularInline):
    model = FamilyMembership
    extra = 0

@admin.register(FamilyUnit)
class FamilyUnitAdmin(ModelAdmin):
    list_display = ['name', 'lead_mentor', 'telegram_link']
    inlines = [FamilyMemberInline]

@admin.register(AuditLog)
class AuditLogAdmin(ModelAdmin):
    list_display = ['timestamp', 'admin', 'action', 'target_user']
    list_filter = ['timestamp']
    readonly_fields = ['admin', 'action', 'target_user', 'timestamp']