import uuid
from django.contrib import admin
from django.utils.translation import gettext_lazy as _
from unfold.admin import ModelAdmin, TabularInline, StackedInline
from unfold.decorators import display

from .models import (
    # Expert
    ExpertProfile, ExpertHeadline, ExpertSkill, ExpertCredential,
    ExpertProject, ProjectGalleryImage, ExpertExperience, JobPreference, ExpertThought,
    # Visionary
    VisionaryProfile, Certification, Project, ProjectImage,
    LearningTarget, GrowthLog, VisionBlock,
    # Founder & Company
    FounderProfile, Company, CompanyMember,
    CompanyService, CompanyMilestone, CompanyNews, ServiceGalleryImage
)

# =========================================================
# 0. SHARED HELPERS
# =========================================================

def get_user_name(obj):
    return obj.user.full_name if hasattr(obj, 'user') and obj.user else "N/A"

get_user_name.short_description = 'Linked User'

def rating_badge(rating):
    return f"{rating} / 5"

# =========================================================
# 1. INLINES (Nested Editing)
# =========================================================

class CompanyMemberInline(TabularInline):
    model = CompanyMember
    extra = 1
    autocomplete_fields = ['user']
    tab = True

class CompanyServiceInline(StackedInline):
    model = CompanyService
    extra = 0
    tab = True

class CompanyMilestoneInline(TabularInline):
    model = CompanyMilestone
    extra = 0
    tab = True

class CompanyNewsInline(StackedInline):
    model = CompanyNews
    extra = 0
    tab = True

# Expert/Visionary Inlines (Summarized for brevity)
class ExpertHeadlineInline(TabularInline): model = ExpertHeadline; extra = 0; tab = True
class ExpertSkillInline(TabularInline): model = ExpertSkill; extra = 0; tab = True
class ExpertCredentialInline(TabularInline): model = ExpertCredential; extra = 0; tab = True
class ExpertExperienceInline(StackedInline): model = ExpertExperience; extra = 0; tab = True
class ExpertProjectInline(StackedInline): model = ExpertProject; extra = 0; tab = True; show_change_link = True
class JobPreferenceInline(TabularInline): model = JobPreference; extra = 0; tab = True
class CertificationInline(TabularInline): model = Certification; extra = 0; tab = True
class VisionaryProjectInline(StackedInline): model = Project; extra = 0; tab = True; show_change_link = True
class LearningTargetInline(TabularInline): model = LearningTarget; extra = 0; tab = True
class GrowthLogInline(TabularInline): model = GrowthLog; extra = 0; tab = True; readonly_fields = ['date']
class VisionBlockInline(StackedInline): model = VisionBlock; extra = 0; tab = True
class ProjectGalleryImageInline(TabularInline): model = ProjectGalleryImage; extra = 1
class VisionaryProjectImageInline(TabularInline): model = ProjectImage; extra = 1

# =========================================================
# 2. MAIN PROFILE ADMINS
# =========================================================

@admin.register(Company)
class CompanyAdmin(ModelAdmin):
    list_display = ("name", "sector", "location", "looking_for", "is_hiring")
    search_fields = ("name", "sector", "location")
    list_filter = ("looking_for", "is_hiring", "sector")
    prepopulated_fields = {"slug": ("name",)}
    inlines = [CompanyMemberInline, CompanyServiceInline, CompanyMilestoneInline, CompanyNewsInline]

@admin.register(CompanyMember)
class CompanyMemberAdmin(ModelAdmin):
    list_display = ("user", "company", "role", "job_title", "is_active")
    list_filter = ("role", "is_active")
    search_fields = ("user__full_name", "company__name", "job_title")
    autocomplete_fields = ['user', 'company']

@admin.register(FounderProfile)
class FounderProfileAdmin(ModelAdmin):
    list_display = ('user', 'current_search', 'collaboration_status')
    search_fields = ('user__full_name',)

@admin.register(ExpertProfile)
class ExpertProfileAdmin(ModelAdmin):
    list_display = [get_user_name, 'location', 'years_experience', 'display_admin_rating', 'created_at']
    list_filter = ['admin_rating', 'years_experience', 'location']
    search_fields = ['user__full_name', 'bio_narrative']
    inlines = [ExpertHeadlineInline, ExpertSkillInline, ExpertCredentialInline, ExpertExperienceInline, ExpertProjectInline, JobPreferenceInline]
    readonly_fields = ['slug']
    @display(description=_("Rating"), label=True)
    def display_admin_rating(self, obj): return rating_badge(obj.admin_rating)

@admin.register(VisionaryProfile)
class VisionaryProfileAdmin(ModelAdmin):
    list_display = [get_user_name, 'institution', 'current_title', 'display_admin_rating']
    search_fields = ['user__full_name', 'institution']
    inlines = [CertificationInline, VisionaryProjectInline, LearningTargetInline, GrowthLogInline, VisionBlockInline]
    readonly_fields = ['slug']
    @display(description=_("Rating"), label=True)
    def display_admin_rating(self, obj): return rating_badge(obj.admin_rating)

# =========================================================
# 3. SUB-MODELS
# =========================================================
@admin.register(ExpertProject)
class ExpertProjectAdmin(ModelAdmin):
    list_display = ['title', 'role', 'client_name']
    inlines = [ProjectGalleryImageInline]

@admin.register(Project)
class VisionaryProjectAdmin(ModelAdmin):
    list_display = ['name', 'created_at']
    inlines = [VisionaryProjectImageInline]

