from django.contrib import admin
from django.utils.translation import gettext_lazy as _
from unfold.admin import ModelAdmin, TabularInline, StackedInline
from unfold.decorators import display
from django.utils.html import format_html # Import this at the top

# 1. IMPORT THE MIXIN
from operations.mixins import SecurityAuditMixin

from .models import (
    ExpertProfile, ExpertHeadline, ExpertSkill, ExpertCredential,
    ExpertProject, ProjectGalleryImage, ExpertExperience, JobPreference, ExpertThought,
    VisionaryProfile, LearningTarget, GrowthLog, VisionBlock,
    FounderProfile, CompanyService, ServiceGalleryImage, CompanyMilestone
)


# =========================================================
# 0. SHARED HELPERS
# =========================================================

def get_user_name(obj):
    return obj.user.full_name


get_user_name.short_description = 'Linked User'


# =========================================================
# 1. INLINES (DEFINED EXPLICITLY)
# =========================================================

# --- EXPERT INLINES ---
class ExpertHeadlineInline(TabularInline):
    model = ExpertHeadline
    extra = 0
    tab = True


class ExpertSkillInline(TabularInline):
    model = ExpertSkill
    extra = 0
    tab = True


class ExpertCredentialInline(TabularInline):
    model = ExpertCredential
    extra = 0
    tab = True


class ExpertExperienceInline(StackedInline):  # Stacked because it has many fields
    model = ExpertExperience
    extra = 0
    tab = True


class ExpertProjectInline(StackedInline):
    model = ExpertProject
    extra = 0
    tab = True


class JobPreferenceInline(TabularInline):
    model = JobPreference
    extra = 0
    tab = True


# --- VISIONARY INLINES ---
class LearningTargetInline(TabularInline):
    model = LearningTarget
    extra = 0
    tab = True


class VisionBlockInline(StackedInline):
    model = VisionBlock
    extra = 0
    tab = True


class GrowthLogInline(TabularInline):
    model = GrowthLog
    extra = 0
    tab = True
    readonly_fields = ['date']


# --- FOUNDER INLINES ---
class CompanyServiceInline(StackedInline):
    model = CompanyService
    extra = 0
    tab = True


class CompanyMilestoneInline(TabularInline):
    model = CompanyMilestone
    extra = 0
    tab = True


# =========================================================
# 2. MAIN PROFILE ADMINS
# =========================================================

from django.contrib import admin
from django.utils.html import format_html
from django.utils.translation import gettext_lazy as _
from unfold.admin import ModelAdmin
from unfold.decorators import display

# --- EXPERT PROFILE ADMIN ---
@admin.register(ExpertProfile)
class ExpertProfileAdmin(SecurityAuditMixin, ModelAdmin):
    ordering = ['-created_at']
    list_display = [get_user_name, 'slug', 'public_link', 'location', 'years_experience', 'admin_rating_badge', 'created_at']
    list_filter = ['admin_rating', 'years_experience', 'location', 'created_at']
    search_fields = ['user__full_name', 'user__phone_number', 'slug', 'bio_narrative']

    inlines = [
        ExpertHeadlineInline, ExpertSkillInline, ExpertCredentialInline,
        ExpertExperienceInline, ExpertProjectInline, JobPreferenceInline
    ]

    fieldsets = (
        ("Basic Info", {
            "fields": ('user', 'slug', 'public_link', 'location', 'years_experience', 'admin_rating', 'cv_file'),
            "classes": ["tab-general"]
        }),
        ("Bio", {
            "fields": ('bio_narrative',),
            "classes": ["tab-bio"]
        }),
    )

    readonly_fields = ['slug', 'public_link']

    @display(description=_("Public Profile Link"))
    def public_link(self, obj):
        # Full clickable link for cPanel/Production
        url = f"https://corelink.et{obj.user.get_absolute_url()}"
        return format_html('<small style="font-family: monospace; color: #4f46e5; font-weight: bold;">{}</small>', url)

    @display(description=_("Vetting Score"), label=True)
    def admin_rating_badge(self, obj):
        rating = obj.admin_rating
        if rating >= 4: return f"{rating} / 5", "green"
        elif rating == 3: return f"{rating} / 5", "amber"
        else: return f"{rating} / 5", "red"


# --- VISIONARY PROFILE ADMIN ---
@admin.register(VisionaryProfile)
class VisionaryProfileAdmin(SecurityAuditMixin, ModelAdmin):
    ordering = ['-created_at']
    list_display = [get_user_name, 'slug', 'public_link', 'institution', 'current_title', 'admin_rating_badge', 'created_at']
    list_filter = ['admin_rating', 'institution', 'created_at']
    search_fields = ['user__full_name', 'slug', 'current_title']

    inlines = [LearningTargetInline, VisionBlockInline, GrowthLogInline]

    fieldsets = (
        ("Identity & URL", {
            "fields": ('user', 'slug', 'public_link', 'institution', 'current_title', 'admin_rating'),
        }),
    )

    readonly_fields = ['slug', 'public_link']

    @display(description=_("Public Profile Link"))
    def public_link(self, obj):
        url = f"https://corelink.et{obj.user.get_absolute_url()}"
        return format_html('<small style="font-family: monospace; color: #4f46e5; font-weight: bold;">{}</small>', url)

    @display(description=_("Admin Rating"), label=True)
    def admin_rating_badge(self, obj):
        colors = {1: "gray", 2: "blue", 3: "purple", 4: "amber", 5: "green"}
        return f"Level {obj.admin_rating}", colors.get(obj.admin_rating, "gray")


# --- FOUNDER PROFILE ADMIN ---
@admin.register(FounderProfile)
class FounderProfileAdmin(SecurityAuditMixin, ModelAdmin):
    ordering = ['-created_at']
    list_display = ['company_name', 'slug', 'public_link', 'founder_name', 'sector', 'location', 'operating_since', 'created_at']
    list_filter = ['sector', 'location', 'created_at']
    search_fields = ['company_name', 'slug', 'founder_name', 'sector', 'user__full_name']

    inlines = [CompanyServiceInline, CompanyMilestoneInline]

    fieldsets = (
        ("Company Info", {
            "fields": ('user', 'company_name', 'slug', 'public_link', 'founder_name', 'sector', 'location', 'operating_since'),
        }),
    )

    readonly_fields = ['slug', 'public_link']

    @display(description=_("Public Profile Link"))
    def public_link(self, obj):
        url = f"https://corelink.et{obj.user.get_absolute_url()}"
        return format_html('<small style="font-family: monospace; color: #4f46e5; font-weight: bold;">{}</small>', url)
# =========================================================
# 3. SUB-MODELS (Thoughts & Galleries)
# =========================================================

@admin.register(ExpertThought)
class ExpertThoughtAdmin(SecurityAuditMixin, ModelAdmin):
    ordering = ['-created_at']
    list_display = ['title', 'profile', 'visibility', 'created_at']
    list_filter = ['visibility', 'created_at']
    search_fields = ['title', 'content', 'profile__user__full_name']


@admin.register(ProjectGalleryImage)
class ProjectGalleryImageAdmin(ModelAdmin):
    list_display = ['project', 'caption', 'image']


@admin.register(ServiceGalleryImage)
class ServiceGalleryImageAdmin(ModelAdmin):
    list_display = ['service', 'caption', 'image']