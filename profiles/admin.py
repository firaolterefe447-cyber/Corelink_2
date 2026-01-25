from django.contrib import admin
from unfold.admin import ModelAdmin, TabularInline, StackedInline
from .models import (
    ExpertProfile, ExpertHeadline, ExpertSkill, ExpertCredential,
    ExpertProject, ProjectGalleryImage, ExpertExperience, JobPreference, ExpertThought,
    VisionaryProfile, LearningTarget, GrowthLog, VisionBlock,
    FounderProfile, CompanyService, ServiceGalleryImage, CompanyMilestone
)


# --- SHARED HELPERS ---
def get_user_name(obj):
    return obj.user.full_name


get_user_name.short_description = 'User'


# --- EXPERT CLUSTER INLINES ---

class ExpertHeadlineInline(TabularInline):
    model = ExpertHeadline
    extra = 0
    tab = True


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


# --- VISIONARY CLUSTER INLINES ---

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


# --- FOUNDER CLUSTER INLINES ---

class CompanyServiceInline(StackedInline):
    model = CompanyService
    fk_name = "founder"
    extra = 0
    tab = True


class CompanyMilestoneInline(TabularInline):
    model = CompanyMilestone
    extra = 0
    tab = True


# --- MAIN PROFILE ADMINS ---

@admin.register(ExpertProfile)
class ExpertProfileAdmin(ModelAdmin):
    list_display = [get_user_name, 'location', 'years_experience', 'admin_rating']
    list_filter = ['admin_rating', 'years_experience', 'location']
    search_fields = ['user__full_name', 'user__phone_number', 'bio_narrative']

    inlines = [
        ExpertHeadlineInline,
        ExpertSkillInline,
        ExpertExperienceInline,
        ExpertProjectInline,
        ExpertCredentialInline,
        JobPreferenceInline
    ]


@admin.register(VisionaryProfile)
class VisionaryProfileAdmin(ModelAdmin):
    list_display = [get_user_name, 'institution', 'current_title', 'star_tier']
    list_filter = ['star_tier', 'institution']
    search_fields = ['user__full_name', 'current_title']

    inlines = [
        LearningTargetInline,
        GrowthLogInline,
        VisionBlockInline
    ]


@admin.register(FounderProfile)
class FounderProfileAdmin(ModelAdmin):
    list_display = ['company_name', 'founder_name', 'sector', 'location']
    list_filter = ['sector', 'location']
    search_fields = ['company_name', 'founder_name', 'sector']

    inlines = [
        CompanyServiceInline,
        CompanyMilestoneInline
    ]


# --- STANDALONE REGISTRATIONS FOR GALLERY/CONTENT ---

@admin.register(ProjectGalleryImage)
class ProjectGalleryImageAdmin(ModelAdmin):
    list_display = ['project', 'caption']


@admin.register(ServiceGalleryImage)
class ServiceGalleryImageAdmin(ModelAdmin):
    list_display = ['service', 'caption']


@admin.register(ExpertThought)
class ExpertThoughtAdmin(ModelAdmin):
    list_display = ['title', 'profile', 'visibility', 'created_at']
    list_filter = ['visibility']
    search_fields = ['title', 'content', 'tags']