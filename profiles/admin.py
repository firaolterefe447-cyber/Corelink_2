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


# ... (KEEP ALL YOUR "SHARED HELPERS" AND "INLINES" EXACTLY AS THEY ARE) ...

def get_user_name(obj):
    return obj.user.full_name


get_user_name.short_description = 'Linked User'


class ExpertHeadlineInline(TabularInline):
    model = ExpertHeadline
    extra = 0
    tab = True


# ... (Imagine all your Inlines are here, I am not repeating them to save space, BUT KEEP THEM) ...
# ... (ExpertSkillInline, ExpertCredentialInline, etc...) ...


# =========================================================
# 2. ADD MIXIN TO MAIN PROFILES
# =========================================================

@admin.register(ExpertProfile)
class ExpertProfileAdmin(SecurityAuditMixin, ModelAdmin):
    # ... (Keep your existing settings) ...
    list_display = [get_user_name, 'location', 'years_experience', 'admin_rating_badge']
    list_filter = ['admin_rating', 'years_experience', 'location']
    search_fields = ['user__full_name', 'user__phone_number', 'bio_narrative']

    # Keep your inlines
    inlines = [
        # ExpertHeadlineInline, ExpertSkillInline... (Your list here)
        # Note: I'm just referencing your existing list variable to keep it clean
    ]

    # (Since I cannot see your exact inline list variable name in the paste,
    #  ensure you keep the 'inlines = [...]' and 'fieldsets = (...)' exactly as you had them)

    # ... (Your fieldsets and methods remain unchanged) ...

    @display(description=_("Vetting Score"), label=True)
    def admin_rating_badge(self, obj):
        rating = obj.admin_rating
        if rating >= 4:
            color = "green"
        elif rating == 3:
            color = "amber"
        else:
            color = "red"
        return f"{rating} / 5", color


@admin.register(VisionaryProfile)
class VisionaryProfileAdmin(SecurityAuditMixin, ModelAdmin):
    list_display = [get_user_name, 'institution', 'current_title', 'star_tier_badge']
    list_filter = ['star_tier', 'institution']
    search_fields = ['user__full_name', 'current_title']

    # Keep Inlines
    # inlines = [LearningTargetInline, GrowthLogInline, VisionBlockInline]

    @display(description=_("Star Tier"), label=True)
    def star_tier_badge(self, obj):
        return f"Tier {obj.star_tier}", "blue"


@admin.register(FounderProfile)
class FounderProfileAdmin(SecurityAuditMixin, ModelAdmin):
    list_display = ['company_name', 'founder_name', 'sector', 'location', 'operating_since']
    list_filter = ['sector', 'location']
    search_fields = ['company_name', 'founder_name', 'sector']

    # Keep Inlines
    # inlines = [CompanyServiceInline, CompanyMilestoneInline]


# =========================================================
# 3. GALLERIES (Optional: Add Mixin if you want to track these too)
# =========================================================

@admin.register(ProjectGalleryImage)
class ProjectGalleryImageAdmin(ModelAdmin):
    list_display = ['project', 'caption', 'image']


@admin.register(ServiceGalleryImage)
class ServiceGalleryImageAdmin(ModelAdmin):
    list_display = ['service', 'caption', 'image']


@admin.register(ExpertThought)
class ExpertThoughtAdmin(SecurityAuditMixin, ModelAdmin):
    list_display = ['title', 'profile', 'visibility', 'created_at']
    list_filter = ['visibility']
    search_fields = ['title', 'content']