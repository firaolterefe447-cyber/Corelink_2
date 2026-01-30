import uuid
import os
from typing import Final
from django.db import models
from django.conf import settings
from django.core.validators import MinValueValidator, MaxValueValidator
from django.utils.translation import gettext_lazy as _

# ==============================================================================
# EXTERNAL DEPENDENCIES
# ==============================================================================
# --- IMPORT FROM CORE ---
from core.models import TimeStampedModel
# --- IMAGE OPTIMIZATION SERVICE ---
# Description: Standardizer for WebP conversion and aspect-ratio maintenance.
from core.services import optimize_standard_image

# ==============================================================================
# DOMAIN CONSTANTS
# ================================================================================
# --- DOMAIN CONSTANTS ---
# Constraints for data integrity and logic boundaries
MIN_RATING: Final = 0
MAX_RATING: Final = 5
MIN_YEAR: Final = 1900
MAX_YEAR: Final = 2100


# ==============================================================================
# FILE UPLOAD HANDLERS
# ==============================================================================
# --- NAMED UPLOAD HANDLERS (Resolves Migration Serialization Error) ---
# Description:
# Django migrations cannot serialize lambda functions. These standalone functions
# define dynamic upload paths based on UUIDs to prevent filename collisions.

def expert_cv_path(instance, filename: str) -> str:
    """Generates path for Expert Resumes: public/resumes/<pk>/<random>.<ext>"""
    ext = filename.split('.')[-1]
    return f"public/resumes/{instance.pk}/{uuid.uuid4().hex[:12]}.{ext}"


def expert_credential_path(instance, filename: str) -> str:
    """Generates path for Private Docs: private/docs/<pk>/<random>.<ext>"""
    ext = filename.split('.')[-1]
    return f"private/docs/{instance.profile.pk}/{uuid.uuid4().hex[:12]}.{ext}"


def portfolio_path(instance, filename: str) -> str:
    """Generates path for Portfolio Images: public/portfolio/<random>.<ext>"""
    ext = filename.split('.')[-1]
    return f"public/portfolio/{uuid.uuid4().hex[:12]}.{ext}"


def founder_cover_path(instance, filename: str) -> str:
    """Generates path for Company Covers: public/covers/<pk>/<random>.<ext>"""
    ext = filename.split('.')[-1]
    return f"public/covers/{instance.pk}/{uuid.uuid4().hex[:12]}.{ext}"


def service_gallery_path(instance, filename: str) -> str:
    """Generates path for Service Gallery: public/services/<random>.<ext>"""
    ext = filename.split('.')[-1]
    return f"public/services/{uuid.uuid4().hex[:12]}.{ext}"


# ==============================================================================
# 1. DOMAIN: THE EXPERT CLUSTER
# ==============================================================================
# --- 1. DOMAIN: THE EXPERT CLUSTER ---

class ExpertProfile(TimeStampedModel):
    """
    Table 4: Professional Operating System.

    Description:
        The anchor profile for the 'EXPERT' role. This serves as the
        professional resume and vetting status container.
        Linked One-to-One with the CustomUser model.
    """
    user = models.OneToOneField(
        settings.AUTH_USER_MODEL,
        on_delete=models.CASCADE,
        primary_key=True,
        related_name='expert_profile',
        verbose_name=("Identity Link")
    )
    location = models.CharField(("HQ Location"), max_length=100, db_index=True)
    bio_narrative = models.TextField(("Deep Biography"), blank=True)
    years_experience = models.PositiveIntegerField(("Seniority"), default=1)
    cv_file = models.FileField(_("PDF Artifact"), upload_to=expert_cv_path, null=True, blank=True)

    # Administrative rating for vetting purposes (Internal use only)
    admin_rating = models.IntegerField(
        _("Competence Score"),
        default=0,
        validators=[MinValueValidator(MIN_RATING), MaxValueValidator(MAX_RATING)],
        db_index=True
    )

    # code [Original Markup - Preserved as comment]
    # Code [Original Markup - Preserved as comment]

    class Meta:
        verbose_name = _("Expert Profile")

    def __str__(self) -> str:
        return f"EXP: {self.user.full_name}"


class ExpertHeadline(models.Model):
    """
    Table 5: Unlimited Identity Titles.

    Description:
        Allows an Expert to hold multiple professional titles (e.g., "Full Stack Dev"
        and "UI Designer") simultaneously, with one designated as primary.
    """
    id = models.UUIDField(primary_key=True, default=uuid.uuid4, editable=False)
    profile = models.ForeignKey(ExpertProfile, on_delete=models.CASCADE, related_name='headlines')
    title = models.CharField(_("Headline"), max_length=120)
    is_primary = models.BooleanField(default=False, db_index=True)
    order = models.PositiveIntegerField(default=0)

    # code [Original Markup - Preserved as comment]
    # Code [Original Markup - Preserved as comment]

    class Meta:
        ordering = ['-is_primary', 'order']


class ExpertSkill(models.Model):
    """
    Table 6: Tracks Verified Competence.

    Description:
        Atomic skill tags associated with an expert. Includes an admin
        verification status workflow.
    """

    class SkillLevel(models.TextChoices):
        JUNIOR = 'JUNIOR', _('Junior')
        SENIOR = 'SENIOR', _('Senior')
        MASTER = 'MASTER', _('Master')

    # code [Original Markup - Preserved as comment]
    # Code [Original Markup - Preserved as comment]

    id = models.UUIDField(primary_key=True, default=uuid.uuid4, editable=False)
    profile = models.ForeignKey(ExpertProfile, on_delete=models.CASCADE, related_name='skills')
    name = models.CharField(_("Tag"), max_length=100, db_index=True)
    description = models.TextField(_("Context"), blank=True)
    level = models.CharField(max_length=20, choices=SkillLevel.choices)
    admin_status = models.CharField(max_length=20, default='PENDING', db_index=True)


class ExpertCredential(TimeStampedModel):
    """
    Table 7: The Private Vault of Trust.

    Description:
        Storage for degrees, certifications, and licenses.
        Files stored here use the 'private' upload handler path.
    """
    id = models.UUIDField(primary_key=True, default=uuid.uuid4, editable=False)
    profile = models.ForeignKey(ExpertProfile, on_delete=models.CASCADE, related_name='credentials')
    institution = models.CharField(max_length=200)
    degree_title = models.CharField(max_length=200)
    year = models.IntegerField()
    verification_file = models.FileField(upload_to=expert_credential_path)
    admin_status = models.CharField(max_length=20, default='PENDING', db_index=True)


class ExpertProject(models.Model):
    """
    Table 8: The Portfolio Narrative.

    Description:
        Case studies or specific projects the expert has worked on.
        Acts as the parent container for gallery images.
    """
    id = models.UUIDField(primary_key=True, default=uuid.uuid4, editable=False)
    profile = models.ForeignKey(ExpertProfile, on_delete=models.CASCADE, related_name='projects')
    title = models.CharField(max_length=200)
    client_name = models.CharField(max_length=200, blank=True)
    role = models.CharField(max_length=100)
    description = models.TextField(_("Narrative Description"))
    order = models.PositiveIntegerField(default=0)

    # code [Original Markup - Preserved as comment]
    # Code [Original Markup - Preserved as comment]

    class Meta:
        ordering = ['order']


class ProjectGalleryImage(models.Model):
    """
    Table 9: Gallery for Expert Projects.

    Description:
        Visual evidence (screenshots, photos) linked to a specific ExpertProject.
        Optimized via core engine to ensure high-performance loading of galleries.
    """
    id = models.UUIDField(primary_key=True, default=uuid.uuid4, editable=False)
    project = models.ForeignKey(ExpertProject, on_delete=models.CASCADE, related_name='gallery')
    image = models.ImageField(upload_to=portfolio_path)
    caption = models.CharField(max_length=200, blank=True)

    def save(self, *args, **kwargs):
        """Standardizes and optimizes portfolio images to WebP."""
        if self.image and hasattr(self.image, 'file'):
            try:
                if not self.image.name.lower().endswith('.webp'):
                    optimized = optimize_standard_image(self.image)
                    if optimized:
                        self.image.save(optimized.name, optimized, save=False)
            except Exception:
                pass
        super().save(*args, **kwargs)


class ExpertExperience(models.Model):
    """
    Table 10: Structured Career History.

    Description:
        Chronological work history (Employment).
    """

    class LocType(models.TextChoices):
        REMOTE = 'REMOTE', _('Remote')
        ON_SITE = 'ON_SITE', _('On-Site')
        HYBRID = 'HYBRID', _('Hybrid')

    # code [Original Markup - Preserved as comment]
    # Code [Original Markup - Preserved as comment]

    id = models.UUIDField(primary_key=True, default=uuid.uuid4, editable=False)
    profile = models.ForeignKey(ExpertProfile, on_delete=models.CASCADE, related_name='experiences')
    company_name = models.CharField(max_length=200)
    role_title = models.CharField(max_length=200)
    start_date = models.DateField()
    end_date = models.DateField(null=True, blank=True)
    is_current = models.BooleanField(default=False)
    location_type = models.CharField(max_length=50, choices=LocType.choices)
    description = models.TextField(blank=True)


class JobPreference(models.Model):
    """
    Table 11: The Job Preference Engine.

    Description:
        Defining what kind of work the expert is looking for
        (e.g., "Full-time Contract" or "Part-time Remote").
    """
    id = models.UUIDField(primary_key=True, default=uuid.uuid4, editable=False)
    expert = models.ForeignKey(ExpertProfile, on_delete=models.CASCADE, related_name='job_preferences')
    role_title = models.CharField(max_length=100)
    work_arrangement = models.CharField(max_length=50)
    commitment_type = models.CharField(max_length=50)
    description = models.TextField(_("Preference Narrative"))
    is_active = models.BooleanField(default=True, db_index=True)


class ExpertThought(TimeStampedModel):
    # Choices: Only Public and Private
    class Visibility(models.TextChoices):
        PUBLIC = 'PUBLIC', 'Public'
        PRIVATE = 'PRIVATE', 'Private'

    id = models.UUIDField(primary_key=True, default=uuid.uuid4, editable=False)
    profile = models.ForeignKey(ExpertProfile, on_delete=models.CASCADE, related_name='thoughts')
    title = models.CharField(max_length=200)
    content = models.TextField(_("Markdown Body"))

    visibility = models.CharField(
        max_length=20,
        choices=Visibility.choices,
        default=Visibility.PUBLIC,
        db_index=True
    )


# ==============================================================================
# 2. DOMAIN: THE VISIONARY CLUSTER
# ==============================================================================
# --- 2. DOMAIN: THE VISIONARY CLUSTER ---

class VisionaryProfile(TimeStampedModel):
    """
    Table 13: Student Tracking.

    Description:
        The anchor profile for the 'VISIONARY' role (Students/Learners).
        Tracks academic location and internal 'Star Tier' ranking.
    """
    user = models.OneToOneField(
        settings.AUTH_USER_MODEL,
        on_delete=models.CASCADE,
        primary_key=True,
        related_name='visionary_profile'
    )
    institution = models.CharField(max_length=200, db_index=True)
    current_title = models.CharField(max_length=100)
    location = models.CharField(max_length=100, db_index=True)
    bio_narrative = models.TextField(blank=True)

    # Internal gamification rank
    star_tier = models.IntegerField(
        default=1,
        validators=[MinValueValidator(1), MaxValueValidator(5)],
        db_index=True
    )


class LearningTarget(models.Model):
    """
    Table 14: Active Kanban for Learning.

    Description:
        Goals that the Visionary is currently pursuing (e.g., "Learn Python").
    """
    id = models.UUIDField(primary_key=True, default=uuid.uuid4, editable=False)
    profile = models.ForeignKey(VisionaryProfile, on_delete=models.CASCADE, related_name='learning_targets')
    skill_name = models.CharField(max_length=100)
    learning_motivation = models.TextField(_("The Why"))
    status = models.CharField(max_length=20, default='INTERESTED', db_index=True)


class GrowthLog(models.Model):
    """
    Table 15: Daily Journal.

    Description:
        A daily or periodic log of progress made by the Visionary.
    """
    id = models.UUIDField(primary_key=True, default=uuid.uuid4, editable=False)
    profile = models.ForeignKey(VisionaryProfile, on_delete=models.CASCADE, related_name='growth_logs')
    date = models.DateField(auto_now=True, db_index=True)
    title = models.CharField(max_length=200)
    narrative = models.TextField()
    is_verified = models.BooleanField(default=False)

    # code [Original Markup - Preserved as comment]
    # Code [Original Markup - Preserved as comment]

    class Meta:
        ordering = ['-date']


class VisionBlock(models.Model):
    """
    Table 16: Manifestos.

    Description:
        Structured essays or 'blocks' of vision statements defining the user's future goals.
    """
    id = models.UUIDField(primary_key=True, default=uuid.uuid4, editable=False)
    profile = models.ForeignKey(VisionaryProfile, on_delete=models.CASCADE, related_name='vision_blocks')
    title = models.CharField(max_length=100)
    content = models.TextField(_("Essay Content"))
    order = models.PositiveIntegerField(default=0)


# ==============================================================================
# 3. DOMAIN: THE FOUNDER CLUSTER
# ==============================================================================
# --- 3. DOMAIN: THE FOUNDER CLUSTER ---

class FounderProfile(TimeStampedModel):
    """
    Table 17: Business Brochure.

    Description:
        The anchor profile for the 'FOUNDER' role (Business Owners/Startups).
        Acts as a company profile page. Covers optimized for platform branding.
    """
    user = models.OneToOneField(
        settings.AUTH_USER_MODEL,
        on_delete=models.CASCADE,
        primary_key=True,
        related_name='founder_profile'
    )
    company_name = models.CharField(max_length=200, db_index=True)
    founder_name = models.CharField(max_length=150)
    sector = models.CharField(max_length=100, db_index=True)
    location = models.CharField(max_length=100)
    operating_since = models.IntegerField(
        null=True,
        blank=True,
        validators=[MinValueValidator(MIN_YEAR), MaxValueValidator(MAX_YEAR)]
    )
    mission_stmt = models.TextField(blank=True)
    cover_image = models.ImageField(upload_to=founder_cover_path, null=True, blank=True)

    def save(self, *args, **kwargs):
        """Optimizes the Company Cover image for high-fidelity displays."""
        if self.cover_image and hasattr(self.cover_image, 'file'):
            try:
                if not self.cover_image.name.lower().endswith('.webp'):
                    optimized = optimize_standard_image(self.cover_image, max_size=(1600, 900))
                    if optimized:
                        self.cover_image.save(optimized.name, optimized, save=False)
            except Exception:
                pass
        super().save(*args, **kwargs)


class CompanyService(models.Model):
    """
    Table 18: B2B Product Catalog.

    Description:
        Listing of services or products offered by the Founder/Company.
    """
    id = models.UUIDField(primary_key=True, default=uuid.uuid4, editable=False)
    founder = models.ForeignKey(FounderProfile, on_delete=models.CASCADE, related_name='services')
    name = models.CharField(max_length=200)
    description = models.TextField(_("Deep Explanation"))
    is_active = models.BooleanField(default=True, db_index=True)
    order = models.PositiveIntegerField(default=0)


class ServiceGalleryImage(models.Model):
    """
    Table 19: Gallery for Services.

    Description:
        Visuals associated with a specific CompanyService. Optimized to ensure
        catalog performance.
    """
    id = models.UUIDField(primary_key=True, default=uuid.uuid4, editable=False)
    service = models.ForeignKey(CompanyService, on_delete=models.CASCADE, related_name='gallery')
    image = models.ImageField(upload_to=service_gallery_path)
    caption = models.CharField(max_length=200, blank=True)

    def save(self, *args, **kwargs):
        """Optimizes service catalog images for the global marketplace."""
        if self.image and hasattr(self.image, 'file'):
            try:
                if not self.image.name.lower().endswith('.webp'):
                    optimized = optimize_standard_image(self.image)
                    if optimized:
                        self.image.save(optimized.name, optimized, save=False)
            except Exception:
                pass
        super().save(*args, **kwargs)


class CompanyMilestone(models.Model):
    """
    Table 20: Narrative Timeline.

    Description:
        Historical timeline events for the company (e.g., "Founded", "Series A").
    """
    id = models.UUIDField(primary_key=True, default=uuid.uuid4, editable=False)
    profile = models.ForeignKey(FounderProfile, on_delete=models.CASCADE, related_name='milestones')
    year = models.IntegerField()
    title = models.CharField(max_length=100)
    description = models.TextField()