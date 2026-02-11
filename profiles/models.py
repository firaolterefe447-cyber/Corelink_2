import uuid
import logging
from typing import Final, Optional
from django.db import models, transaction
from django.conf import settings
from django.core.validators import MinValueValidator, MaxValueValidator,FileExtensionValidator
from django.utils.translation import gettext_lazy as _
from django.db.models import Q, CheckConstraint
from django.utils.text import slugify
# ==============================================================================
# POSTGRESQL SPECIFIC IMPORTS
# High-performance constraints and indexing for Hahu Cloud / Scalable Infra
# ==============================================================================
from django.db.models import CheckConstraint, UniqueConstraint, Q, Index
from django.db.models.signals import post_save
from django.dispatch import receiver

# ==============================================================================
# EXTERNAL DEPENDENCIES
# ==============================================================================
# --- IMPORT FROM CORE ---
# Ensure core.models exists in your project structure
from core.models import TimeStampedModel
# --- IMAGE OPTIMIZATION SERVICE ---
# Ensure this service handles exceptions internally or returns None on failure
from core.services import optimize_standard_image

# Setup logging to capture optimization errors without crashing the request
logger = logging.getLogger(__name__)

# ==============================================================================
# DOMAIN CONSTANTS
# ==============================================================================
MIN_RATING: Final[int] = 0
MAX_RATING: Final[int] = 5
MIN_YEAR: Final[int] = 1900
MAX_YEAR: Final[int] = 2100


# ==============================================================================
# FILE UPLOAD HANDLERS
# partitioned by PK to prevent filesystem exhaustion on large buckets
# ==============================================================================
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

class ExpertProfile(TimeStampedModel):
    """
    Table 4: Professional Operating System.
    """
    user = models.OneToOneField(
        settings.AUTH_USER_MODEL,
        on_delete=models.CASCADE,
        primary_key=True,
        related_name='expert_profile',
        verbose_name=_("Identity Link")
    )

    # New Field for URL support
    slug = models.SlugField(_("Profile Slug"), unique=True, null=True, blank=True, db_index=True)

    location = models.CharField(_("HQ Location"), max_length=100, db_index=True)
    bio_narrative = models.TextField(_("Deep Biography"), blank=True)

    # OPTIMIZATION: SmallInteger uses 2 bytes vs 4 bytes.
    years_experience = models.PositiveSmallIntegerField(_("Seniority"), default=1)

    cv_file = models.FileField(
        _("PDF Artifact"),
        upload_to=expert_cv_path,
        null=True,
        blank=True,
        # SECURITY: Only allow PDFs to prevent malware uploads
        validators=[FileExtensionValidator(allowed_extensions=['pdf'])]
    )

    # OPTIMIZATION: SmallInteger is sufficient for 0-5 rating.
    admin_rating = models.PositiveSmallIntegerField(
        _("Competence Score"),
        default=0,
        validators=[MinValueValidator(MIN_RATING), MaxValueValidator(MAX_RATING)],
        db_index=True
    )

    class Meta:
        verbose_name = _("Expert Profile")
        verbose_name_plural = _("Expert Profiles")
        # SCALABILITY: Enforce logic at Database level (Postgres)
        constraints = [
            CheckConstraint(
                check=Q(admin_rating__gte=MIN_RATING) & Q(admin_rating__lte=MAX_RATING),
                name="expert_rating_range_check"
            )
        ]

    def __str__(self) -> str:
        # Optimization: Use self.user_id to avoid an implicit SQL JOIN
        return f"EXP: {self.user_id}"


class ExpertHeadline(models.Model):
    """
    Table 5: Unlimited Identity Titles.
    """
    id = models.UUIDField(primary_key=True, default=uuid.uuid4, editable=False)
    profile = models.ForeignKey(ExpertProfile, on_delete=models.CASCADE, related_name='headlines')
    title = models.CharField(_("Headline"), max_length=120)
    is_primary = models.BooleanField(default=False, db_index=True)
    order = models.PositiveIntegerField(default=0)

    class Meta:
        ordering = ['-is_primary', 'order']
        # ROBUSTNESS: Ensure only one primary headline exists per profile
        constraints = [
            UniqueConstraint(
                fields=['profile'],
                condition=Q(is_primary=True),
                name='unique_primary_headline_per_profile'
            )
        ]

    def __str__(self):
        return f"{self.title} ({self.profile_id})"


class ExpertSkill(models.Model):
    """
    Table 6: Tracks Verified Competence.
    """

    class SkillLevel(models.TextChoices):
        JUNIOR = 'JUNIOR', _('Junior')
        SENIOR = 'SENIOR', _('Senior')
        MASTER = 'MASTER', _('Master')

    id = models.UUIDField(primary_key=True, default=uuid.uuid4, editable=False)
    profile = models.ForeignKey(ExpertProfile, on_delete=models.CASCADE, related_name='skills')
    name = models.CharField(_("Tag"), max_length=100, db_index=True)
    description = models.TextField(_("Context"), blank=True)
    level = models.CharField(max_length=20, choices=SkillLevel.choices)
    admin_status = models.CharField(max_length=20, default='PENDING', db_index=True)

    class Meta:
        # PERFORMANCE: Composite index allows O(1) filtering for "Verified skills for Profile X"
        indexes = [
            Index(fields=['profile', 'admin_status'], name='skill_status_idx'),
        ]
        verbose_name = _("Expert Skill")


class ExpertCredential(TimeStampedModel):
    """
    Table 7: The Private Vault of Trust.
    """
    id = models.UUIDField(primary_key=True, default=uuid.uuid4, editable=False)
    profile = models.ForeignKey(ExpertProfile, on_delete=models.CASCADE, related_name='credentials')
    institution = models.CharField(max_length=200)
    degree_title = models.CharField(max_length=200)
    year = models.PositiveSmallIntegerField()  # Optimized from IntegerField
    verification_file = models.FileField(upload_to=expert_credential_path)
    admin_status = models.CharField(max_length=20, default='PENDING', db_index=True)


class ExpertProject(models.Model):
    """
    Table 8: The Portfolio Narrative.
    """
    id = models.UUIDField(primary_key=True, default=uuid.uuid4, editable=False)
    profile = models.ForeignKey(ExpertProfile, on_delete=models.CASCADE, related_name='projects')
    title = models.CharField(max_length=200)
    client_name = models.CharField(max_length=200, blank=True)
    role = models.CharField(max_length=100)
    description = models.TextField(_("Narrative Description"))
    order = models.PositiveIntegerField(default=0)

    class Meta:
        ordering = ['order']


class ProjectGalleryImage(models.Model):
    """
    Table 9: Gallery for Expert Projects.
    """
    id = models.UUIDField(primary_key=True, default=uuid.uuid4, editable=False)
    project = models.ForeignKey(ExpertProject, on_delete=models.CASCADE, related_name='gallery')
    image = models.ImageField(upload_to=portfolio_path)
    caption = models.CharField(max_length=200, blank=True)

    # Note: Optimization handled via signals below


class ExpertExperience(models.Model):
    """
    Table 10: Structured Career History.
    """

    class LocType(models.TextChoices):
        REMOTE = 'REMOTE', _('Remote')
        ON_SITE = 'ON_SITE', _('On-Site')
        HYBRID = 'HYBRID', _('Hybrid')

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
    """
    id = models.UUIDField(primary_key=True, default=uuid.uuid4, editable=False)
    expert = models.ForeignKey(ExpertProfile, on_delete=models.CASCADE, related_name='job_preferences')
    role_title = models.CharField(max_length=100)
    work_arrangement = models.CharField(max_length=50)
    commitment_type = models.CharField(max_length=50)
    description = models.TextField(_("Preference Narrative"))
    is_active = models.BooleanField(default=True, db_index=True)


class ExpertThought(TimeStampedModel):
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

class VisionaryProfile(TimeStampedModel):
    """
    Table 13: Student Tracking.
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

    # Standardized Field: admin_rating replaces star_tier
    # Matches the ExpertProfile configuration
    admin_rating = models.PositiveSmallIntegerField(
        _("Admin Rating"),
        default=0,
        validators=[MinValueValidator(0), MaxValueValidator(5)],
        db_index=True
    )

    # NEW: Professional URL Slug
    slug = models.SlugField(
        max_length=255,
        unique=True,
        blank=True,
        null=True,  # Safety for existing rows
        db_index=True,
        help_text="Auto-generated URL name (e.g. abebe-bikila)"
    )

    class Meta:
        verbose_name = _("Visionary Profile")
        verbose_name_plural = _("Visionary Profiles")
        constraints = [
            CheckConstraint(
                check=Q(admin_rating__gte=0) & Q(admin_rating__lte=5),
                name="visionary_rating_range_check"
            )
        ]

    def save(self, *args, **kwargs):
        # Auto-generate slug if it doesn't exist
        if not self.slug:
            # Try to get full name, fallback to username, fallback to 'user'
            base_name = self.user.get_full_name()
            if not base_name:
                base_name = self.user.username or "user"

            # Create base slug
            base_slug = slugify(base_name)

            # Ensure uniqueness (e.g., abebe-bikila, abebe-bikila-1)
            slug = base_slug
            counter = 1
            while VisionaryProfile.objects.filter(slug=slug).exclude(pk=self.pk).exists():
                slug = f"{base_slug}-{counter}"
                counter += 1

            self.slug = slug

        super().save(*args, **kwargs)

    def __str__(self) -> str:
        return f"VIS: {self.user_id}"
class LearningTarget(models.Model):
    # 1. Define exactly 3 Choices
    STATUS_CHOICES = [
        ('INTERESTED', 'Interested'),
        ('LEARNING', 'Learning'),
        ('MASTERED', 'Mastered'),
    ]

    id = models.UUIDField(primary_key=True, default=uuid.uuid4, editable=False)
    profile = models.ForeignKey('VisionaryProfile', on_delete=models.CASCADE, related_name='learning_targets')
    skill_name = models.CharField(max_length=100)
    learning_motivation = models.TextField(_("The Why"))

    # 2. Keep default='INTERESTED' here for database safety,
    # but we will hide it in the form below.
    status = models.CharField(
        max_length=20,
        choices=STATUS_CHOICES,
        default='INTERESTED',
        db_index=True
    )
class GrowthLog(models.Model):
    """
    Table 15: Daily Journal.
    """
    id = models.UUIDField(primary_key=True, default=uuid.uuid4, editable=False)
    profile = models.ForeignKey(VisionaryProfile, on_delete=models.CASCADE, related_name='growth_logs')
    date = models.DateField(auto_now=True, db_index=True)
    title = models.CharField(max_length=200)
    narrative = models.TextField()
    is_verified = models.BooleanField(default=False)

    class Meta:
        ordering = ['-date']


class VisionBlock(models.Model):
    """
    Table 16: Manifestos.
    """
    id = models.UUIDField(primary_key=True, default=uuid.uuid4, editable=False)
    profile = models.ForeignKey(VisionaryProfile, on_delete=models.CASCADE, related_name='vision_blocks')
    title = models.CharField(max_length=100)
    content = models.TextField(_("Essay Content"))
    order = models.PositiveIntegerField(default=0)


# ==============================================================================
# 3. DOMAIN: THE FOUNDER CLUSTER
# ==============================================================================

class FounderProfile(TimeStampedModel):
    """
    Table 17: Business Brochure.
    """
    user = models.OneToOneField(
        settings.AUTH_USER_MODEL,
        on_delete=models.CASCADE,
        primary_key=True,
        related_name='founder_profile'
    )

    # New Field for Name-based URL support
    slug = models.SlugField(_("Profile Slug"), unique=True, null=True, blank=True, db_index=True)

    company_name = models.CharField(max_length=200, db_index=True)
    founder_name = models.CharField(max_length=150)
    sector = models.CharField(max_length=100, db_index=True)
    location = models.CharField(max_length=100)

    # OPTIMIZATION: SmallInteger for years (1900-2100 fits easily)
    operating_since = models.PositiveSmallIntegerField(
        null=True,
        blank=True,
        validators=[MinValueValidator(MIN_YEAR), MaxValueValidator(MAX_YEAR)]
    )
    mission_stmt = models.TextField(blank=True)
    cover_image = models.ImageField(upload_to=founder_cover_path, null=True, blank=True)

    # Optimization handled via signals


class CompanyService(models.Model):
    """
    Table 18: B2B Product Catalog.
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
    """
    id = models.UUIDField(primary_key=True, default=uuid.uuid4, editable=False)
    service = models.ForeignKey(CompanyService, on_delete=models.CASCADE, related_name='gallery')
    image = models.ImageField(upload_to=service_gallery_path)
    caption = models.CharField(max_length=200, blank=True)


class CompanyMilestone(models.Model):
    """
    Table 20: Narrative Timeline.
    """
    id = models.UUIDField(primary_key=True, default=uuid.uuid4, editable=False)
    profile = models.ForeignKey(FounderProfile, on_delete=models.CASCADE, related_name='milestones')
    year = models.IntegerField()
    title = models.CharField(max_length=100)
    description = models.TextField()


# ==============================================================================
# SCALING & SIGNAL HANDLERS
# ==============================================================================

def _perform_optimization(instance_id, model_class, field_name: str):
    """
    Internal helper to perform the actual heavy lifting.
    In a true microservices setup, this logic would live in a Celery Worker.
    """
    try:
        # Re-fetch the object to ensure we have the latest committed data
        instance = model_class.objects.get(pk=instance_id)
        image_field = getattr(instance, field_name)

        if not image_field or not hasattr(image_field, 'file'):
            return

        # Check file extension to avoid redundant processing
        if not image_field.name.lower().endswith('.webp'):
            optimized = optimize_standard_image(image_field)
            if optimized:
                # Save the new file content to storage
                # save=False avoids triggering the signal loop recursively
                image_field.save(optimized.name, optimized, save=False)

                # ATOMIC UPDATE: Only update the image column.
                # This prevents overwriting text changes made by the user
                # while the image was processing.
                model_class.objects.filter(pk=instance.pk).update(
                    **{field_name: image_field.name}
                )
    except model_class.DoesNotExist:
        logger.warning(f"Optimization failed: {model_class.__name__} {instance_id} not found.")
    except Exception as e:
        logger.error(f"Image optimization error for {model_class.__name__} {instance_id}: {str(e)}")


@receiver(post_save, sender=ProjectGalleryImage)
@receiver(post_save, sender=FounderProfile)
@receiver(post_save, sender=ServiceGalleryImage)
def optimize_images_async_placeholder(sender, instance, created, **kwargs):
    """
    Handles image optimization robustly.
    Uses transaction.on_commit to ensure the DB row exists before processing starts.
    This mimics a task queue behavior without requiring Celery immediately.
    """

    # Determine the field name based on the sender model
    target_field = 'image'
    if sender == FounderProfile:
        target_field = 'cover_image'

    # Only schedule if the field actually has data
    if getattr(instance, target_field, None):
        # transaction.on_commit is CRITICAL for Hahu/Postgres.
        # It ensures the 'INSERT' is fully committed before we try to read/update the file.
        transaction.on_commit(
            lambda: _perform_optimization(instance.pk, sender, target_field)
        )