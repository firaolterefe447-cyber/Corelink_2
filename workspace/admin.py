from django.contrib import admin
from unfold.admin import ModelAdmin
from .models import TeamFormationRequest, SupportRequest

@admin.register(TeamFormationRequest)
class TeamRequestAdmin(ModelAdmin):
    list_display = ['id', 'initiator', 'status', 'created_at']
    list_filter = ['status']
    search_fields = ['initiator__full_name']

@admin.register(SupportRequest)
class SupportRequestAdmin(ModelAdmin):
    list_display = ['id', 'user', 'request_type', 'status', 'agreement_at']
    list_filter = ['request_type', 'status']