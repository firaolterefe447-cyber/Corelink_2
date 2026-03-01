# admin.py
from django.contrib import admin
from django.db.models import Count
from django.utils.html import format_html
from django.utils.translation import gettext_lazy as _
from django.urls import reverse

# Unfold Framework
from unfold.admin import ModelAdmin, TabularInline, StackedInline
from unfold.decorators import display
from unfold.contrib.filters.admin import (
    FieldTextFilter,
    RangeNumericFilter,
)

# Domain Models
from .models import (
    # Expert Cluster
    ExpertProfile, ExpertHeadline, ExpertSkill, ExpertCredential,
    ExpertProject, ProjectGalleryImage, ExpertExperience, JobPreference, ExpertThought,
    # Visionary Cluster
    VisionaryProfile, Certification, Project, ProjectImage,
    LearningTarget, GrowthLog, VisionBlock,
    # Company Cluster
    Company, CompanyMember, CompanyService, ServiceGalleryImage,
    CompanyMilestone, CompanyNews, NewsGalleryImage, CompanySocialLink, CompanyContactMethod,
    # Founder Cluster
    FounderProfile
)


# ==============================================================================
# 0. UI HELPERS & DECORATORS
# ==============================================================================

def get_admin_url(obj):
    """Helper to generate admin URLs for related objects."""
    return reverse(f'admin:{obj._meta.app_label}_{obj._meta.model_name}_change', args=[obj.pk])


def star_rating(value):
    """Generates a visual star rating representation."""
    if value is None: return "-"
    stars = "⭐" * int(value)
    return format_html(
        f'<span class="text-emerald-600 font-bold">{stars}</span> <span class="text-gray-400 text-xs">({value}/5)</span>')


# ==============================================================================
# 1. INLINE CONFIGURATIONS ("INLINE SORCERY")
# ==============================================================================

# --- Expert Inlines ---
class ExpertHeadlineInline(TabularInline):
    model = ExpertHeadline
    extra = 0
    tab = True
    fields = ('title', 'is_primary', 'order')
    ordering = ('-is_primary', 'order')


class ExpertSkillInline(TabularInline):
    model = ExpertSkill
    extra = 0
    tab = True
    fields = ('name', 'level', 'admin_status', 'description')
    list_editable = ('admin_status',)


class ExpertCredentialInline(TabularInline):
    model = ExpertCredential
    extra = 0
    tab = True
    fields = ('institution', 'degree_title', 'year', 'verification_file', 'admin_status')
    readonly_fields = ('created_at',)


class ExpertExperienceInline(StackedInline):
    model = ExpertExperience
    extra = 0
    tab = True
    fieldsets = (
        (None, {'fields': (('company_name', 'role_title'), ('start_date', 'end_date'), ('is_current', 'location_type'),
                           'description')}),
    )


class JobPreferenceInline(TabularInline):
    model = JobPreference
    extra = 0
    tab = True
    fields = ('role_title', 'work_arrangement', 'commitment_type', 'is_active')


class ExpertThoughtInline(StackedInline):
    model = ExpertThought
    extra = 0
    tab = True
    fields = ('title', 'visibility', 'content')


# --- Visionary Inlines ---
class CertificationInline(TabularInline):
    model = Certification
    extra = 0
    tab = True
    fields = ('name', 'issuing_organization', 'issue_date', 'certificate_link', 'certificate_file')


class GrowthLogInline(TabularInline):
    model = GrowthLog
    extra = 0
    tab = True
    readonly_fields = ('date',)
    fields = ('date', 'category', 'title', 'is_verified')


class LearningTargetInline(TabularInline):
    model = LearningTarget
    extra = 0
    tab = True
    fields = ('skill_name', 'status', 'progress_bar', 'learning_motivation')


class VisionBlockInline(StackedInline):
    model = VisionBlock
    extra = 0
    tab = True
    fields = ('title', 'order', 'content')


# --- Company Inlines ---
class CompanySocialLinkInline(TabularInline):
    model = CompanySocialLink
    extra = 1
    tab = True


class CompanyContactMethodInline(TabularInline):
    model = CompanyContactMethod
    extra = 1
    tab = True


class CompanyMilestoneInline(TabularInline):
    model = CompanyMilestone
    extra = 0
    tab = True
    ordering = ('-year',)


class CompanyMemberInline(TabularInline):
    model = CompanyMember
    extra = 0
    tab = True
    autocomplete_fields = ['user']
    fields = ('user', 'role', 'job_title', 'is_active')


# --- Gallery Inlines (Strictly Separated) ---
class ExpertProjectGalleryImageInline(TabularInline):
    model = ProjectGalleryImage
    extra = 1


class VisionaryProjectImageInline(TabularInline):
    model = ProjectImage  # Corrected Model Link
    extra = 1


class ServiceGalleryImageInline(TabularInline):
    model = ServiceGalleryImage
    extra = 1


class NewsGalleryImageInline(TabularInline):
    model = NewsGalleryImage
    extra = 1


# ==============================================================================
# 2. CORE ADMIN DEFINITIONS ("THE THRONE ROOM")
# ==============================================================================

@admin.register(ExpertProfile)
class ExpertProfileAdmin(ModelAdmin):
    # FIXED: 'collaboration_status' added to list_display to support list_editable
    list_display = ('user_identity', 'location_badge', 'seniority', 'collaboration_status', 'rating_display',
                    'last_signal_update')
    list_filter = (
        ('admin_rating', RangeNumericFilter),
        'collaboration_status',
        'current_search',
        ('years_experience', RangeNumericFilter),
        'location'
    )
    search_fields = ('user__email', 'user__first_name', 'user__last_name', 'bio_narrative', 'slug')
    readonly_fields = ('slug', 'user', 'last_signal_update', 'created_at', 'updated_at')
    autocomplete_fields = ['user']
    list_editable = ('collaboration_status',)

    fieldsets = (
        (_("👑 Identity & Access"), {
            "fields": (("user", "slug"), "location"),
            "classes": ("tab-content",),
        }),
        (_("📜 Professional Narrative"), {
            "fields": ("bio_narrative", "right_now", "years_experience"),
            "classes": ("tab-content",),
        }),
        (_("📡 Signals & Search"), {
            "fields": (("current_search", "collaboration_status"), "last_signal_update"),
            "classes": ("tab-content", "bg-gray-50"),
        }),
        (_("⭐ Assets & Scoring"), {
            "fields": ("cv_file", "admin_rating"),
            "classes": ("tab-content",),
        }),
        (_("System Metadata"), {
            "fields": ("created_at", "updated_at"),
            "classes": ("collapse",),
        }),
    )

    inlines = [
        ExpertHeadlineInline,
        ExpertSkillInline,
        ExpertExperienceInline,
        ExpertCredentialInline,
        JobPreferenceInline,
        ExpertThoughtInline
    ]

    @display(description=_("Expert Identity"), ordering='user__last_name')
    def user_identity(self, obj):
        return format_html(
            '<div class="font-semibold text-gray-900">{}</div><div class="text-xs text-gray-500">{}</div>',
            obj.user.get_full_name() or obj.user.username,
            obj.user.email
        )

    @display(description=_("Rating"), ordering='admin_rating')
    def rating_display(self, obj):
        return star_rating(obj.admin_rating)

    @display(description=_("HQ"), ordering='location')
    def location_badge(self, obj):
        return format_html('<span class="text-xs font-mono bg-gray-100 px-2 py-1 rounded">{}</span>', obj.location)

    @display(description=_("Exp (Yrs)"), ordering='years_experience')
    def seniority(self, obj):
        return f"{obj.years_experience} yrs"


@admin.register(VisionaryProfile)
class VisionaryProfileAdmin(ModelAdmin):
    list_display = ('user_identity', 'academic_info', 'interest_pill', 'rating_display', 'collaboration_status')
    list_filter = ('institution', 'field_of_interest', 'collaboration_status', 'admin_rating')
    search_fields = ('user__email', 'user__full_name', 'institution', 'headline', 'slug')
    readonly_fields = ('slug', 'user', 'last_signal_update', 'created_at', 'updated_at')

    fieldsets = (
        (_("🎓 Academic Identity"), {
            "fields": (("user", "slug"), ("institution", "location"), ("current_title", "field_of_interest")),
        }),
        (_("🔭 Vision & Narrative"), {
            "fields": ("headline", "bio_narrative", "right_now"),
        }),
        (_("📡 Status & Signals"), {
            "fields": (("current_search", "collaboration_status"), ("admin_rating", "last_signal_update")),
        }),
    )

    inlines = [
        CertificationInline,
        LearningTargetInline,
        GrowthLogInline,
        VisionBlockInline
    ]

    @display(description=_("Visionary"), ordering='user__last_name')
    def user_identity(self, obj):
        return format_html(
            '<div>{}</div><div class="text-xs text-gray-500">{}</div>',
            obj.user.get_full_name(),
            obj.institution or "No Institution"
        )

    @display(description=_("Academic Context"))
    def academic_info(self, obj):
        return f"{obj.current_title} @ {obj.institution}" if obj.institution else "-"

    @display(description=_("Field"), ordering='field_of_interest')
    def interest_pill(self, obj):
        if not obj.field_of_interest: return "-"
        return format_html('<span class="bg-indigo-50 text-indigo-700 px-2 py-1 rounded text-xs">{}</span>',
                           obj.field_of_interest)

    @display(description=_("Rating"), ordering='admin_rating')
    def rating_display(self, obj):
        return star_rating(obj.admin_rating)


@admin.register(Company)
class CompanyAdmin(ModelAdmin):
    # FIXED: 'looking_for' and 'is_hiring' added to list_display to support list_editable
    list_display = ('brand_identity', 'sector_badge', 'location', 'looking_for', 'is_hiring', 'operating_since')
    list_filter = ('is_hiring', 'looking_for', 'sector', 'operating_since')
    search_fields = ('name', 'slug', 'mission_stmt')
    readonly_fields = ('slug', 'created_at', 'updated_at')
    list_editable = ('is_hiring', 'looking_for')

    fieldsets = (
        (_("🏢 Corporate Headquarters"), {
            "fields": (("name", "slug"), ("sector", "operating_since"), "location"),
        }),
        (_("🎨 Brand Assets"), {
            "fields": (("logo", "cover_image"), "mission_stmt"),
        }),
        (_("🎯 Objectives & Hiring"), {
            "fields": (("looking_for", "is_hiring"),),
        }),
    )

    inlines = [
        CompanyContactMethodInline,
        CompanySocialLinkInline,
        CompanyMemberInline,
        CompanyMilestoneInline,
    ]

    @display(description=_("Company"), ordering='name')
    def brand_identity(self, obj):
        img_src = obj.logo.url if obj.logo else ""
        img_html = f'<img src="{img_src}" class="w-8 h-8 rounded object-cover mr-2">' if img_src else ''
        return format_html(f'<div class="flex items-center">{img_html}<span>{obj.name}</span></div>')

    @display(description=_("Sector"), ordering='sector')
    def sector_badge(self, obj):
        return format_html('<span class="bg-gray-100 text-gray-700 px-2 py-1 rounded text-xs">{}</span>', obj.sector)


@admin.register(FounderProfile)
class FounderProfileAdmin(ModelAdmin):
    list_display = ('user_display', 'legacy_company', 'collaboration_status', 'last_signal_update')
    list_filter = ('collaboration_status', 'current_search')
    search_fields = ('user__email', 'user__full_name', 'company_name')
    readonly_fields = ('slug', 'user', 'last_signal_update', 'created_at', 'updated_at')

    fieldsets = (
        (_("👤 Founder Identity"), {
            "fields": ("user", "slug", "right_now"),
        }),
        (_("📡 Operational Status"), {
            "fields": (("current_search", "collaboration_status"), "last_signal_update"),
        }),
        (_("⚠️ Legacy Data (Migration)"), {
            "classes": ("collapse", "bg-amber-50"),
            "description": "Fields preserved from previous schema. Do not edit unless correcting migration errors.",
            "fields": ("company_name", "sector", "location", "mission_stmt"),
        }),
    )

    @display(description=_("Founder"))
    def user_display(self, obj):
        return obj.user

    @display(description=_("Legacy Company"))
    def legacy_company(self, obj):
        return obj.company_name or "-"


# ==============================================================================
# 3. INDEPENDENT MODULE ADMINS
# ==============================================================================

@admin.register(CompanyNews)
class CompanyNewsAdmin(ModelAdmin):
    list_display = ('title', 'company', 'is_published', 'published_date')
    list_filter = ('is_published', 'published_date', 'company')
    search_fields = ('title', 'content', 'company__name')
    prepopulated_fields = {'slug': ('title',)}
    autocomplete_fields = ['company']

    inlines = [NewsGalleryImageInline]

    fieldsets = (
        (None, {
            "fields": ("company", "title", "slug")
        }),
        (_("Content Body"), {
            "fields": ("cover_image", "excerpt", "content")
        }),
        (_("Publishing Control"), {
            "fields": (("is_published", "published_date"),)
        })
    )


@admin.register(CompanyService)
class CompanyServiceAdmin(ModelAdmin):
    list_display = ('name', 'company', 'is_active', 'order')
    list_filter = ('is_active', 'company')
    search_fields = ('name', 'description')
    autocomplete_fields = ['company']
    inlines = [ServiceGalleryImageInline]


@admin.register(ExpertProject)
class ExpertProjectAdmin(ModelAdmin):
    """
    Project Admin allows adding multiple gallery images.
    Uses ExpertProjectGalleryImageInline (Model: ProjectGalleryImage).
    """
    list_display = ('title', 'profile_link', 'role', 'client_name')
    search_fields = ('title', 'profile__user__email')
    inlines = [ExpertProjectGalleryImageInline]

    @display(description=_("Expert Profile"))
    def profile_link(self, obj):
        url = get_admin_url(obj.profile)
        return format_html(f'<a href="{url}" class="text-blue-600 hover:text-blue-900">View Profile</a>')


@admin.register(Project)
class VisionaryProjectAdmin(ModelAdmin):
    """
    Visionary Project Admin.
    FIXED: Added search_fields to support JobApplicationAdmin.autocomplete_fields.
    """
    # ADD THIS LINE:
    search_fields = ('name',)

    list_display = ('name', 'profile_link', 'created_at')
    inlines = [VisionaryProjectImageInline]

    @display(description=_("Visionary Profile"))
    def profile_link(self, obj):
        url = get_admin_url(obj.profile)
        return format_html(f'<a href="{url}" class="text-blue-600 hover:text-blue-900">View Profile</a>')
@admin.register(CompanyMember)
class CompanyMemberAdmin(ModelAdmin):
    # FIXED: 'role' added to list_display to support list_editable
    list_display = ('user', 'company', 'role', 'job_title', 'is_active')
    list_filter = ('role', 'is_active', 'company')
    search_fields = ('user__full_name', 'user__email', 'company__name')
    autocomplete_fields = ['user', 'company']
    list_editable = ('is_active', 'role')


# ==============================================================================
# 4. SUPPORTING ADMINS
# ==============================================================================
admin.site.register(ExpertSkill)
admin.site.register(ExpertThought)