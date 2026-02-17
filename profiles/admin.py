from django.contrib import admin
from django.utils.html import format_html
from django.utils.translation import gettext_lazy as _
from unfold.admin import ModelAdmin, TabularInline, StackedInline
from unfold.decorators import display

# --- IMPORT ALL MODELS ---
from .models import (
    # Expert
    ExpertProfile, ExpertHeadline, ExpertSkill, ExpertCredential,
    ExpertProject, ProjectGalleryImage, ExpertExperience, JobPreference, ExpertThought,
    # Visionary
    VisionaryProfile, Certification, Project, ProjectImage,
    LearningTarget, GrowthLog, VisionBlock,
    # Founder
    FounderProfile, CompanyService, ServiceGalleryImage, CompanyMilestone
)


# =========================================================
# 0. SHARED HELPERS
# =========================================================

def get_user_name(obj):
    if hasattr(obj, 'user'):
        return obj.user.full_name
    return "N/A"


get_user_name.short_description = 'Linked User'


def rating_badge(rating):
    """Returns a color-coded badge for ratings."""
    if rating >= 4:
        return f"{rating} / 5"
    return f"{rating} / 5"


# =========================================================
# 1. INLINES (For Sidebar/Nested Editing)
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


class ExpertExperienceInline(StackedInline):
    model = ExpertExperience
    extra = 0
    tab = True


class ExpertProjectInline(StackedInline):
    model = ExpertProject
    extra = 0
    show_change_link = True
    tab = True


class JobPreferenceInline(TabularInline):
    model = JobPreference
    extra = 0
    tab = True


# --- VISIONARY INLINES ---
class CertificationInline(TabularInline):
    model = Certification
    extra = 0
    tab = True


class VisionaryProjectInline(StackedInline):
    model = Project
    extra = 0
    show_change_link = True
    tab = True
    verbose_name = "Visionary Project"


class LearningTargetInline(TabularInline):
    model = LearningTarget
    extra = 0
    tab = True


class GrowthLogInline(TabularInline):
    model = GrowthLog
    extra = 0
    tab = True
    readonly_fields = ['date']


class VisionBlockInline(StackedInline):
    model = VisionBlock
    extra = 0
    tab = True


# --- FOUNDER INLINES ---
class CompanyServiceInline(StackedInline):
    model = CompanyService
    extra = 0
    show_change_link = True
    tab = True


class CompanyMilestoneInline(TabularInline):
    model = CompanyMilestone
    extra = 0
    tab = True


# --- GALLERY INLINES ---
class ProjectGalleryImageInline(TabularInline):
    model = ProjectGalleryImage
    extra = 1


class VisionaryProjectImageInline(TabularInline):
    model = ProjectImage
    extra = 1


class ServiceGalleryImageInline(TabularInline):
    model = ServiceGalleryImage
    extra = 1


# =========================================================
# 2. MAIN PROFILE ADMINS
# =========================================================

@admin.register(ExpertProfile)
class ExpertProfileAdmin(ModelAdmin):
    ordering = ['-created_at']
    list_display = [get_user_name, 'location', 'years_experience', 'display_admin_rating', 'created_at']
    list_filter = ['admin_rating', 'years_experience', 'location', 'created_at']
    search_fields = ['user__full_name', 'user__email', 'user__phone_number', 'bio_narrative', 'location']

    inlines = [
        ExpertHeadlineInline, ExpertSkillInline, ExpertCredentialInline,
        ExpertExperienceInline, ExpertProjectInline, JobPreferenceInline
    ]

    fieldsets = (
        ("Basic Info", {
            "fields": ('user', 'slug', 'location', 'years_experience', 'admin_rating', 'cv_file'),
        }),
        ("Narrative", {
            "fields": ('bio_narrative',),
        }),
    )
    readonly_fields = ['slug']

    @display(description=_("Rating"), label=True)
    def display_admin_rating(self, obj):
        return rating_badge(obj.admin_rating)


@admin.register(VisionaryProfile)
class VisionaryProfileAdmin(ModelAdmin):
    ordering = ['-created_at']
    list_display = [get_user_name, 'institution', 'current_title', 'current_search', 'display_admin_rating']
    list_filter = ['admin_rating', 'current_search', 'institution', 'created_at']
    search_fields = ['user__full_name', 'user__email', 'institution', 'field_of_interest']

    inlines = [
        CertificationInline, VisionaryProjectInline,
        LearningTargetInline, GrowthLogInline, VisionBlockInline
    ]

    fieldsets = (
        ("Identity", {
            "fields": ('user', 'slug', 'institution', 'current_title', 'field_of_interest', 'location', 'admin_rating'),
        }),
        ("Status & Goals", {
            "fields": ('current_search', 'right_now'),
        }),
        ("Narratives", {
            "fields": ('journey_narrative', 'bio_narrative', 'headline'),
        }),
    )
    readonly_fields = ['slug']

    @display(description=_("Rating"), label=True)
    def display_admin_rating(self, obj):
        return rating_badge(obj.admin_rating)


@admin.register(FounderProfile)
class FounderProfileAdmin(ModelAdmin):
    list_display = [
        'company_name',
        'founder_name',
        'job_title',
        'sector',
        'location',
        'mission_stmt',
        'slug',
        'created_at'
    ]

    list_filter = ['sector', 'location', 'created_at']
    search_fields = [
        'company_name',
        'founder_name',
        'job_title',
        'sector',
        'mission_stmt'
    ]

    inlines = [CompanyServiceInline, CompanyMilestoneInline]

    fieldsets = (
        (_("Database Identity"), {
            "fields": ('user', 'slug'),
        }),
        (_("Business Data"), {
            "fields": (
                'company_name',
                'founder_name',
                'job_title',
                'sector',
                'location',
                'operating_since'
            ),
        }),
        (_("Raw Narrative"), {
            "fields": ('mission_stmt',),
        }),
        (_("Media"), {
            "fields": ('cover_image',),
        }),
    )

    readonly_fields = ['slug']

    def get_queryset(self, request):
        return super().get_queryset(request).select_related('user')


# =========================================================
# 3. GLOBAL TABLE ADMINS
# =========================================================

# --- EXPERT SUB-MODELS ---
@admin.register(ExpertProject)
class ExpertProjectAdmin(ModelAdmin):
    list_display = ['title', 'profile_user', 'role', 'client_name']
    search_fields = ['title', 'profile__user__full_name']
    inlines = [ProjectGalleryImageInline]

    def profile_user(self, obj): return obj.profile.user.full_name

    profile_user.short_description = "Expert"


@admin.register(ExpertSkill)
class ExpertSkillAdmin(ModelAdmin):
    list_display = ['name', 'profile_user', 'level', 'admin_status']
    list_filter = ['level', 'admin_status']
    search_fields = ['name', 'profile__user__full_name']

    def profile_user(self, obj): return obj.profile.user.full_name


@admin.register(ExpertCredential)
class ExpertCredentialAdmin(ModelAdmin):
    list_display = ['degree_title', 'institution', 'profile_user', 'admin_status', 'year']
    list_filter = ['admin_status', 'year']

    def profile_user(self, obj): return obj.profile.user.full_name


@admin.register(ExpertThought)
class ExpertThoughtAdmin(ModelAdmin):
    list_display = ['title', 'profile_user', 'visibility', 'created_at']
    list_filter = ['visibility']

    def profile_user(self, obj): return obj.profile.user.full_name


# --- VISIONARY SUB-MODELS ---
@admin.register(Project)
class VisionaryProjectAdmin(ModelAdmin):
    verbose_name = "Visionary Project"
    list_display = ['name', 'profile_user', 'created_at']
    search_fields = ['name', 'profile__user__full_name']
    inlines = [VisionaryProjectImageInline]

    def profile_user(self, obj): return obj.profile.user.full_name


@admin.register(GrowthLog)
class GrowthLogAdmin(ModelAdmin):
    list_display = ['date', 'title', 'category', 'profile_user', 'is_verified']
    list_filter = ['category', 'is_verified', 'date']
    list_editable = ['is_verified']

    def profile_user(self, obj): return obj.profile.user.full_name


@admin.register(Certification)
class CertificationAdmin(ModelAdmin):
    list_display = ['name', 'issuing_organization', 'profile_user', 'issue_date']

    def profile_user(self, obj): return obj.profile.user.full_name


# --- FOUNDER SUB-MODELS ---
@admin.register(CompanyService)
class CompanyServiceAdmin(ModelAdmin):
    list_display = ['name', 'founder_company', 'is_active']
    list_filter = ['is_active']
    inlines = [ServiceGalleryImageInline]

    def founder_company(self, obj): return obj.founder.company_name