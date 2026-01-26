from django.contrib import admin
from django.contrib.auth.admin import UserAdmin as BaseUserAdmin
from unfold.admin import ModelAdmin
from .models import CustomUser, UniversalSocialLink, UniversalContactMethod, IDSequence

class SocialLinkInline(admin.TabularInline):
    model = UniversalSocialLink
    extra = 0
    tab = True

class ContactMethodInline(admin.TabularInline):
    model = UniversalContactMethod
    extra = 0
    tab = True

@admin.register(CustomUser)
class UserAdmin(BaseUserAdmin, ModelAdmin):
    # Added 'telegram_handle' to the list view
    list_display = ['phone_number', 'full_name', 'role', 'telegram_handle', 'is_staff', 'is_verified']
    list_filter = ['role', 'is_verified', 'is_staff']
    search_fields = ['phone_number', 'full_name', 'telegram_handle']
    ordering = ['phone_number']
    inlines = [ContactMethodInline, SocialLinkInline]

    fieldsets = (
        (None, {'fields': ('phone_number', 'password')}),
        # Added 'telegram_handle' to the Identity fieldset
        ('Identity', {'fields': ('full_name', 'telegram_handle', 'role', 'corelink_id', 'avatar', 'is_verified')}),
        ('Permissions', {'fields': ('is_active', 'is_staff', 'is_superuser')}),
    )

@admin.register(IDSequence)
class IDSequenceAdmin(ModelAdmin):
    list_display = ['prefix', 'year', 'last_number']

