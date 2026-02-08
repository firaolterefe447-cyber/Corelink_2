from django.contrib import admin
from django.utils.translation import gettext_lazy as _
from unfold.admin import ModelAdmin, TabularInline, StackedInline
from unfold.decorators import display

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

@admin.register(ExpertProfile)
class ExpertProfileAdmin(SecurityAuditMixin, ModelAdmin):
    # SORTING: Newest profiles first
    ordering = ['-created_at']

    list_display = [get_user_name, 'location', 'years_experience', 'admin_rating_badge', 'created_at']
    list_filter = ['admin_rating', 'years_experience', 'location', 'created_at']
    search_fields = ['user__full_name', 'user__phone_number', 'bio_narrative']

    # Organize the page with tabs using Unfold
    inlines = [
        ExpertHeadlineInline,
        ExpertSkillInline,
        ExpertCredentialInline,
        ExpertExperienceInline,
        ExpertProjectInline,
        JobPreferenceInline
    ]

    fieldsets = (
        ("Basic Info", {
            "fields": ('user', 'location', 'years_experience', 'admin_rating', 'cv_file'),
            "classes": ["tab-general"]
        }),
        ("Bio", {
            "fields": ('bio_narrative',),
            "classes": ["tab-bio"]
        }),
    )

    @display(description=_("Vetting Score"), label=True)
    def admin_rating_badge(self, obj):
        rating = obj.admin_rating
        if rating >= 4:
            return f"{rating} / 5", "green"
        elif rating == 3:
            return f"{rating} / 5", "amber"
        else:
            return f"{rating} / 5", "red"


@admin.register(VisionaryProfile)
class VisionaryProfileAdmin(SecurityAuditMixin, ModelAdmin):
    # SORTING: Newest profiles first
    ordering = ['-created_at']

    # 1. Update list_display and list_filter to use the new field name
    list_display = [get_user_name, 'institution', 'current_title', 'admin_rating_badge', 'created_at']
    list_filter = ['admin_rating', 'institution', 'created_at'] # Fixed the E116 error here
    search_fields = ['user__full_name', 'current_title']

    inlines = [LearningTargetInline, VisionBlockInline, GrowthLogInline]

    # 2. Update the badge method to point to admin_rating
    @display(description=_("Admin Rating"), label=True)
    def admin_rating_badge(self, obj):
        colors = {1: "gray", 2: "blue", 3: "purple", 4: "amber", 5: "green"}
        # Use obj.admin_rating instead of obj.star_tier
        return f"Level {obj.admin_rating}", colors.get(obj.admin_rating, "gray")


@admin.register(FounderProfile)
class FounderProfileAdmin(SecurityAuditMixin, ModelAdmin):
    # SORTING: Newest profiles first
    ordering = ['-created_at']

    list_display = ['company_name', 'founder_name', 'sector', 'location', 'operating_since', 'created_at']
    list_filter = ['sector', 'location', 'created_at']
    search_fields = ['company_name', 'founder_name', 'sector', 'user__full_name']

    inlines = [CompanyServiceInline, CompanyMilestoneInline]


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