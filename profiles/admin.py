from django.contrib import admin
from django.utils.translation import gettext_lazy as _

# Unfold Imports
from unfold.admin import ModelAdmin, TabularInline, StackedInline
from unfold.decorators import display

# Model Imports
from .models import (
    ExpertProfile, ExpertHeadline, ExpertSkill, ExpertCredential,
    ExpertProject, ProjectGalleryImage, ExpertExperience, JobPreference, ExpertThought,
    VisionaryProfile, LearningTarget, GrowthLog, VisionBlock,
    FounderProfile, CompanyService, ServiceGalleryImage, CompanyMilestone
)


# ==============================================================================
# SHARED HELPERS
# ==============================================================================

def get_user_name(obj):
    return obj.user.full_name
get_user_name.short_description = 'Linked User'


# ==============================================================================
# INLINES - EXPERT CLUSTER
# ==============================================================================

class ExpertHeadlineInline(TabularInline):
    model = ExpertHeadline
    extra = 0
    tab = True # Appears in "Professional Details" area via fieldset ordering

class ExpertSkillInline(TabularInline):
    model = ExpertSkill
    extra = 0
    tab = True

class ExpertCredentialInline(StackedInline):
    model = ExpertCredential
    extra = 0
    tab = True

class ExpertExperienceInline(StackedInline):
    model = ExpertExperience
    extra = 0
    tab = True

class ExpertProjectInline(StackedInline):
    model = ExpertProject
    extra = 0
    tab = True

class JobPreferenceInline(TabularInline):
    model = JobPreference
    fk_name = "expert"
    extra = 0
    tab = True


# ==============================================================================
# INLINES - VISIONARY & FOUNDER
# ==============================================================================

class LearningTargetInline(TabularInline):
    model = LearningTarget
    extra = 0
    tab = True

class GrowthLogInline(TabularInline):
    model = GrowthLog
    extra = 0
    tab = True

class VisionBlockInline(StackedInline):
    model = VisionBlock
    extra = 0
    tab = True

class CompanyServiceInline(StackedInline):
    model = CompanyService
    fk_name = "founder"
    extra = 0
    tab = True

class CompanyMilestoneInline(TabularInline):
    model = CompanyMilestone
    extra = 0
    tab = True


# ==============================================================================
# EXPERT PROFILE ADMIN (The Big One)
# ==============================================================================

@admin.register(ExpertProfile)
class ExpertProfileAdmin(ModelAdmin):
    list_display = [get_user_name, 'location', 'years_experience', 'admin_rating_badge']
    list_filter = ['admin_rating', 'years_experience', 'location']
    search_fields = ['user__full_name', 'user__phone_number', 'bio_narrative']

    # Inlines are distributed to tabs based on Unfold logic + Fieldset order
    inlines = [
        ExpertHeadlineInline,
        ExpertSkillInline,
        ExpertExperienceInline,
        ExpertProjectInline,
        ExpertCredentialInline,
        JobPreferenceInline
    ]

    # FIELDSETS (Mapped to settings.py Tabs)
    fieldsets = (
        (_("Profile Overview"), {
            "fields": ('user', 'location', 'bio_narrative', 'cv_file'),
            "classes": ["tab-overview"]
        }),
        (_("Professional Details"), {
            "fields": ('years_experience',),
            "classes": ["tab-details"]
        }),
        (_("Vetting & Compliance"), {
            "fields": ('admin_rating',),
            "classes": ["tab-vetting"]
        }),
    )

    @display(description=_("Vetting Score"), label=True)
    def admin_rating_badge(self, obj):
        """Visual representation of the expert's rating"""
        rating = obj.admin_rating
        if rating >= 4:
            color = "green"
        elif rating == 3:
            color = "amber"
        else:
            color = "red"
        return f"{rating} / 5", color


# ==============================================================================
# VISIONARY PROFILE ADMIN
# ==============================================================================

@admin.register(VisionaryProfile)
class VisionaryProfileAdmin(ModelAdmin):
    list_display = [get_user_name, 'institution', 'current_title', 'star_tier_badge']
    list_filter = ['star_tier', 'institution']
    search_fields = ['user__full_name', 'current_title']

    inlines = [
        LearningTargetInline,
        GrowthLogInline,
        VisionBlockInline
    ]

    @display(description=_("Star Tier"), label=True)
    def star_tier_badge(self, obj):
        return f"Tier {obj.star_tier}", "blue"


# ==============================================================================
# FOUNDER PROFILE ADMIN
# ==============================================================================

@admin.register(FounderProfile)
class FounderProfileAdmin(ModelAdmin):
    list_display = ['company_name', 'founder_name', 'sector', 'location', 'operating_since']
    list_filter = ['sector', 'location']
    search_fields = ['company_name', 'founder_name', 'sector']

    inlines = [
        CompanyServiceInline,
        CompanyMilestoneInline
    ]


# ==============================================================================
# CONTENT & GALLERIES (Standalone)
# ==============================================================================

@admin.register(ProjectGalleryImage)
class ProjectGalleryImageAdmin(ModelAdmin):
    list_display = ['project', 'caption', 'image']

@admin.register(ServiceGalleryImage)
class ServiceGalleryImageAdmin(ModelAdmin):
    list_display = ['service', 'caption', 'image']

@admin.register(ExpertThought)
class ExpertThoughtAdmin(ModelAdmin):
    list_display = ['title', 'profile', 'visibility', 'created_at']
    list_filter = ['visibility']
    search_fields = ['title', 'content']