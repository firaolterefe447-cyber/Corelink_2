"""
Technical Specification for Profile Model Refactoring and Optimization
Domain: Core Platform Models
Description: Comprehensive model definitions for Expert, Visionary, Company, and Founder profiles.
"""

import logging
import uuid
from typing import Any, Final, List, Optional, Tuple

from django.conf import settings
from django.core.validators import FileExtensionValidator, MaxValueValidator, MinValueValidator,MinLengthValidator
from django.db import models, transaction
from django.db.models import CheckConstraint, Index, Q, UniqueConstraint
from django.db.models.signals import post_save
from django.dispatch import receiver
from django.urls import reverse
from django.utils import timezone
from django.utils.text import slugify
from django.utils.translation import gettext_lazy as _

# ==============================================================================
# EXTERNAL DEPENDENCIES
# ==============================================================================
from core.models import TimeStampedModel
from core.services import optimize_standard_image

logger = logging.getLogger(__name__)

# ==============================================================================
# DOMAIN CONSTANTS
# ==============================================================================
MIN_RATING: Final[int] = 0
MAX_RATING: Final[int] = 5
MIN_YEAR: Final[int] = 1900
MAX_YEAR: Final[int] = 2100

SEARCH_OPTIONS: Final[List[Tuple[str, str]]] = [
    ('INTERN', _('Looking for an Internship')),
    ('FUNDING', _('Looking for Funding')),
    ('STARTUP', _('Looking for a Startup Team')),
    ('PROJECT', _('Looking for a Project to join')),
    ('MINDSET', _('Looking to meet people with the same mindset')),
    ('LEARNING', _('Just focusing on Studying')),
    ('FULL_TIME', _('Looking for a Full-time Job')),
    ('PART_TIME', _('Looking for a Part-time Job')),
]

COLLAB_CHOICES: Final[List[Tuple[str, str]]] = [
    ('OPEN', _('Open to Collaborate')),
    ('BUSY', _(' Deep Work (Slow Response)')),
    ('CLOSED', _('Not Accepting Requests')),
]


# ==============================================================================
# FILE UPLOAD HANDLERS
# Partitioned by PK to prevent filesystem exhaustion on large buckets
# ==============================================================================
def expert_cv_path(instance: Any, filename: str) -> str:
    ext = filename.split('.')[-1]
    return f"public/resumes/{instance.pk}/{uuid.uuid4().hex[:12]}.{ext}"


def expert_credential_path(instance: Any, filename: str) -> str:
    ext = filename.split('.')[-1]
    return f"private/docs/{instance.profile.pk}/{uuid.uuid4().hex[:12]}.{ext}"


def portfolio_path(instance: Any, filename: str) -> str:
    ext = filename.split('.')[-1]
    return f"public/portfolio/{uuid.uuid4().hex[:12]}.{ext}"


def company_logo_path(instance: Any, filename: str) -> str:
    return f"companies/{instance.id}/logo/{filename}"


def company_cover_path(instance: Any, filename: str) -> str:
    return f"companies/{instance.id}/cover/{filename}"


def news_cover_path(instance: Any, filename: str) -> str:
    return f"companies/{instance.company.id}/news/covers/{filename}"


def news_gallery_path(instance: Any, filename: str) -> str:
    return f"companies/{instance.news.company.id}/news/gallery/{filename}"
# ==============================================================================
# FILE UPLOAD HANDLERS
# Partitioned by PK to prevent filesystem exhaustion on large buckets
# ==============================================================================
def expert_cv_path(instance: Any, filename: str) -> str:
    ext = filename.split('.')[-1]
    return f"public/resumes/{instance.pk}/{uuid.uuid4().hex[:12]}.{ext}"

def expert_credential_path(instance: Any, filename: str) -> str:
    ext = filename.split('.')[-1]
    return f"private/docs/{instance.profile.pk}/{uuid.uuid4().hex[:12]}.{ext}"

def portfolio_path(instance: Any, filename: str) -> str:
    ext = filename.split('.')[-1]
    return f"public/portfolio/{uuid.uuid4().hex[:12]}.{ext}"

def company_logo_path(instance: Any, filename: str) -> str:
    return f"companies/{instance.id}/logo/{filename}"

def company_cover_path(instance: Any, filename: str) -> str:
    return f"companies/{instance.id}/cover/{filename}"

def news_cover_path(instance: Any, filename: str) -> str:
    return f"companies/{instance.company.id}/news/covers/{filename}"

def news_gallery_path(instance: Any, filename: str) -> str:
    return f"companies/{instance.news.company.id}/news/gallery/{filename}"


# ==============================================================================
# LEGACY MIGRATION STUBS (DO NOT DELETE)
# Required to prevent historical Django migrations from crashing.
# ==============================================================================
def founder_cover_path(instance: Any, filename: str) -> str:
    return f"legacy/covers/{filename}"

def founder_logo_path(instance: Any, filename: str) -> str:
    return f"legacy/logos/{filename}"

def service_gallery_path(instance: Any, filename: str) -> str:
    return f"legacy/services/{filename}"

# ==============================================================================
# 1. DOMAIN: THE EXPERT CLUSTER
# ==============================================================================

class ExpertProfile(TimeStampedModel):
    """
    Core identity model for Expert Users. Contains bio-narratives, search objectives,
    and availability metrics utilized by the recommendation engine.
    """
    user = models.OneToOneField(
        settings.AUTH_USER_MODEL,
        on_delete=models.CASCADE,
        primary_key=True,
        related_name='expert_profile',
        verbose_name=_("Identity Link")
    )

    # --- Metadata & URLs ---
    slug = models.SlugField(_("Profile Slug"), unique=True, null=True, blank=True, db_index=True)
    location = models.CharField(_("HQ Location"), max_length=100, db_index=True)

    # --- Professional Narrative ---
    bio_narrative = models.TextField(_("Deep Biography"), blank=True)
    years_experience = models.PositiveSmallIntegerField(_("Seniority"), default=1)
    right_now = models.TextField(
        _("Current Focus"),
        max_length=1000,
        validators=[
            MinLengthValidator(
                200,
                message=_(
                    "Your mission details must be at least 200 characters. Share more context to attract the right people!")
            )
        ],
        null=True,
        blank=True
    )

    # --- Operational Status ---
    current_search = models.CharField(
        _("Current Objective"),
        max_length=20,
        choices=SEARCH_OPTIONS,
        default='LEARNING',
        null=True, blank=True,
        db_index=True
    )
    collaboration_status = models.CharField(
        _("Availability"),
        max_length=20,
        choices=COLLAB_CHOICES,
        default='OPEN'
    )
    # Replace the existing last_signal_update field with this:
    last_signal_update = models.DateTimeField(
        default=timezone.now,
        help_text=_("Timestamp of the latest update. Used to calculate signal decay.")
    )

    # --- Assets & Scoring ---
    cv_file = models.FileField(
        _("PDF Artifact"),
        upload_to=expert_cv_path,
        null=True, blank=True,
        validators=[FileExtensionValidator(allowed_extensions=['pdf'])]
    )
    admin_rating = models.PositiveSmallIntegerField(
        _("Competence Score"),
        default=MIN_RATING,
        validators=[MinValueValidator(MIN_RATING), MaxValueValidator(MAX_RATING)],
        db_index=True
    )
    is_rating_locked = models.BooleanField(
        _("Admin Rating Lock"),
        default=False,
        help_text=_("Check this to stop the AI Oracle from auto-updating this rating.")
    )
    class Meta:
        verbose_name = _("Expert Profile")
        verbose_name_plural = _("Expert Profiles")
        constraints = [
            CheckConstraint(
                check=Q(admin_rating__gte=MIN_RATING) & Q(admin_rating__lte=MAX_RATING),
                name="expert_rating_range_check"
            )
        ]

    @classmethod
    def from_db(cls, db: str, field_names: List[str], values: List[Any]) -> 'ExpertProfile':
        """Overrides model instantiation to accurately capture initial states for signal decay calculations."""
        instance = super().from_db(db, field_names, values)
        if 'right_now' in field_names:
            instance._initial_right_now = instance.right_now
        if 'current_search' in field_names:
            instance._initial_current_search = instance.current_search
        if 'collaboration_status' in field_names:
            instance._initial_collaboration_status = instance.collaboration_status
        return instance

    def save(self, *args: Any, **kwargs: Any) -> None:
        """Ensures state changes trigger bandwidth updates."""
        if self.pk:
            changed = False
            if hasattr(self, '_initial_right_now') and self.right_now != getattr(self, '_initial_right_now'):
                changed = True
            if hasattr(self, '_initial_current_search') and self.current_search != getattr(self,
                                                                                           '_initial_current_search'):
                changed = True
            if hasattr(self, '_initial_collaboration_status') and self.collaboration_status != getattr(self,
                                                                                                       '_initial_collaboration_status'):
                changed = True

            if changed:
                self.last_signal_update = timezone.now()

        super().save(*args, **kwargs)

        # Reset trackers post-save
        self._initial_right_now = self.right_now
        self._initial_current_search = self.current_search
        self._initial_collaboration_status = self.collaboration_status
    @property
    def is_available(self) -> bool:
        """Determines if the expert is open to immediate collaboration."""
        return self.collaboration_status == 'OPEN'

    def __str__(self) -> str:
        return f"Expert: {self.user_id}"


class ExpertHeadline(models.Model):
    """Unlimited Identity Titles mapping for Expert Profiles."""
    id = models.UUIDField(primary_key=True, default=uuid.uuid4, editable=False)
    profile = models.ForeignKey(ExpertProfile, on_delete=models.CASCADE, related_name='headlines')
    title = models.CharField(_("Headline"), max_length=120)
    is_primary = models.BooleanField(default=False, db_index=True)
    order = models.PositiveIntegerField(default=0)

    class Meta:
        ordering = ['-is_primary', 'order']
        constraints = [
            UniqueConstraint(
                fields=['profile'],
                condition=Q(is_primary=True),
                name='unique_primary_headline_per_profile'
            )
        ]

    def __str__(self) -> str:
        return f"{self.title} ({self.profile_id})"


class ExpertSkill(models.Model):
    """Tracks verified technical and soft competencies for Experts."""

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
        verbose_name = _("Expert Skill")
        indexes = [Index(fields=['profile', 'admin_status'], name='skill_status_idx')]



class ExpertCredential(TimeStampedModel):
    """Secure vault for academic and professional certifications."""
    id = models.UUIDField(primary_key=True, default=uuid.uuid4, editable=False)
    profile = models.ForeignKey(ExpertProfile, on_delete=models.CASCADE, related_name='credentials')
    institution = models.CharField(max_length=200)
    degree_title = models.CharField(max_length=200)
    year = models.PositiveSmallIntegerField()
    verification_file = models.FileField(upload_to=expert_credential_path)

    # New field for personal reflection/description
    personal_reflection = models.TextField(
        blank=True,
        null=True,
        help_text="A personal reflection or description of what you learned and achieved with this credential."
    )

    admin_status = models.CharField(max_length=20, default='PENDING', db_index=True)

    def __str__(self):
        return f"{self.degree_title} from {self.institution}"
class ExpertProject(models.Model):
    """Portfolio narratives outlining the Expert's project history."""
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
    """Visual gallery assets linked to an ExpertProject."""
    id = models.UUIDField(primary_key=True, default=uuid.uuid4, editable=False)
    project = models.ForeignKey(ExpertProject, on_delete=models.CASCADE, related_name='gallery')
    image = models.ImageField(upload_to=portfolio_path)
    caption = models.CharField(max_length=200, blank=True)


class ExpertExperience(models.Model):
    """Structured career timeline mapped to specific roles and companies."""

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
    """Dynamic preference engine utilized by HR matching algorithms."""
    id = models.UUIDField(primary_key=True, default=uuid.uuid4, editable=False)
    expert = models.ForeignKey(ExpertProfile, on_delete=models.CASCADE, related_name='job_preferences')
    role_title = models.CharField(max_length=100)
    work_arrangement = models.CharField(max_length=50)
    commitment_type = models.CharField(max_length=50)
    description = models.TextField(_("Preference Narrative"))
    is_active = models.BooleanField(default=True, db_index=True)


class ExpertThought(TimeStampedModel):
    """Markdown-supported thought leadership publishing block."""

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
    Central identity model for the Visionary tier. Bridges authenticated users
    to the platform's mentoring and application systems.
    """
    user = models.OneToOneField(
        settings.AUTH_USER_MODEL,
        on_delete=models.CASCADE,
        primary_key=True,
        related_name='visionary_profile'
    )

    # --- Identity & Academic Status ---
    slug = models.SlugField(_("Profile URL Slug"), max_length=255, unique=True, blank=True, null=True, db_index=True)
    institution = models.CharField(_("Institution / School"), max_length=200, db_index=True, null=True, blank=True)
    current_title = models.CharField(max_length=100, null=True, blank=True)
    field_of_interest = models.CharField(_("Primary Interest"), max_length=100, null=True, blank=True, db_index=True)
    location = models.CharField(_("Location"), max_length=100, db_index=True, null=True, blank=True)

    # --- Narrative & Vision ---
    bio_narrative = models.TextField(_("Long-term Goal"), blank=True)
    headline = models.CharField(_("Professional Headline"), max_length=500, null=True, blank=True)
    right_now = models.TextField(
        _("Current Focus"),
        max_length=1000,
        validators=[
            MinLengthValidator(
                200,
                message=_(
                    "Your mission details must be at least 200 characters. Share more context to attract the right people!")
            )
        ],
        null=True,
        blank=True
    )

    # --- Operational Status ---
    current_search = models.CharField(
        _("Current Objective"),
        max_length=20,
        choices=SEARCH_OPTIONS,
        default='LEARNING',
        null=True, blank=True,
        db_index=True
    )
    collaboration_status = models.CharField(
        _("Availability"),
        max_length=20,
        choices=COLLAB_CHOICES,
        default='OPEN'
    )
    last_signal_update = models.DateTimeField(default=timezone.now)
    admin_rating = models.PositiveSmallIntegerField(
        _("Admin Rating"),
        default=0,
        validators=[MinValueValidator(0), MaxValueValidator(5)],
        db_index=True
    )
    is_rating_locked = models.BooleanField(
        _("Admin Rating Lock"),
        default=False,
        help_text=_("Check this to stop the AI Oracle from auto-updating this rating.")
    )

    class Meta:
        verbose_name = _("Visionary Profile")
        verbose_name_plural = _("Visionary Profiles")
        ordering = ['-created_at']
        constraints = [
            CheckConstraint(
                check=Q(admin_rating__gte=0) & Q(admin_rating__lte=5),
                name="visionary_rating_range_check"
            )
        ]

    @classmethod
    def from_db(cls, db: str, field_names: List[str], values: List[Any]) -> 'VisionaryProfile':
        """Overrides model instantiation to accurately capture initial states for signal decay calculations."""
        instance = super().from_db(db, field_names, values)
        if 'right_now' in field_names:
            instance._initial_right_now = instance.right_now
        if 'current_search' in field_names:
            instance._initial_current_search = instance.current_search
        if 'collaboration_status' in field_names:
            instance._initial_collaboration_status = instance.collaboration_status
        return instance

    def save(self, *args: Any, **kwargs: Any) -> None:
        """
        Ensures URL slugs are securely generated and state changes trigger bandwidth updates.
        """
        if self.pk:
            changed = False
            if hasattr(self, '_initial_right_now') and self.right_now != getattr(self, '_initial_right_now'):
                changed = True
            if hasattr(self, '_initial_current_search') and self.current_search != getattr(self,
                                                                                           '_initial_current_search'):
                changed = True
            if hasattr(self, '_initial_collaboration_status') and self.collaboration_status != getattr(self,
                                                                                                       '_initial_collaboration_status'):
                changed = True

            if changed:
                self.last_signal_update = timezone.now()

        # Slug Generation
        if not self.slug:
            base_name = getattr(self.user, 'full_name', getattr(self.user, 'username', 'user'))
            base_slug = slugify(base_name)
            slug = base_slug
            counter = 1
            while VisionaryProfile.objects.filter(slug=slug).exclude(pk=self.pk).exists():
                slug = f"{base_slug}-{counter}"
                counter += 1
            self.slug = slug

        super().save(*args, **kwargs)

        # Reset trackers post-save
        self._initial_right_now = self.right_now
        self._initial_current_search = self.current_search
        self._initial_collaboration_status = self.collaboration_status

    def __str__(self) -> str:
        user_display = getattr(self.user, 'full_name', getattr(self.user, 'username', str(self.user.pk)))
        return f"Visionary: {user_display}"


class Certification(models.Model):
    """Stores credential proofs and personal growth reflections."""
    id = models.UUIDField(primary_key=True, default=uuid.uuid4, editable=False)
    profile = models.ForeignKey(VisionaryProfile, on_delete=models.CASCADE, related_name='certifications')

    name = models.CharField(_("Certificate Name"), max_length=200, null=True, blank=True)
    issuing_organization = models.CharField(_("Organization"), max_length=200, null=True, blank=True)

    learning_reflection = models.TextField(_("Learning Reflection"), null=True, blank=True)
    key_takeaways = models.CharField(_("Key Takeaways"), max_length=500, null=True, blank=True)

    certificate_file = models.FileField(_("Certificate File"), upload_to='certs/%Y/', null=True, blank=True)
    issue_date = models.DateField(_("Date Issued"), null=True, blank=True)
    certificate_link = models.URLField(_("Credential URL"), null=True, blank=True)

    class Meta:
        ordering = ['-issue_date']
        verbose_name = _("Certification")
        verbose_name_plural = _("Certifications")

    def __str__(self) -> str:
        return self.name or "Untitled Certificate"


class Project(models.Model):
    """Showcase matrix for Visionary practical application of skills."""
    id = models.UUIDField(primary_key=True, default=uuid.uuid4, editable=False)
    profile = models.ForeignKey(VisionaryProfile, on_delete=models.CASCADE, related_name='projects')

    name = models.CharField(_("Project Title"), max_length=200, null=True, blank=True)
    problem = models.TextField(_("Problem Statement"), null=True, blank=True)
    solution = models.TextField(_("My Solution"), null=True, blank=True)
    link = models.URLField(_("Live Link / GitHub"), null=True, blank=True)
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        ordering = ['-created_at']

    def __str__(self) -> str:
        return self.name or "Untitled Project"


class ProjectImage(models.Model):
    """Gallery mapping for Visionary Projects."""
    project = models.ForeignKey(Project, on_delete=models.CASCADE, related_name='gallery')
    file = models.ImageField(upload_to='projects/')
    caption = models.CharField(max_length=150, blank=True)


class GrowthLog(models.Model):
    """Daily habit and knowledge tracking framework."""
    LOG_TYPES = [
        ('LEARNING', _('Study/Learning')),
        ('WORK', _('Project Work')),
        ('LIFE', _('Personal/Habits')),
    ]

    id = models.UUIDField(primary_key=True, default=uuid.uuid4, editable=False)
    profile = models.ForeignKey(VisionaryProfile, on_delete=models.CASCADE, related_name='growth_logs')

    date = models.DateField(auto_now_add=True, db_index=True)
    category = models.CharField(max_length=20, choices=LOG_TYPES, default='LEARNING', db_index=True)
    title = models.CharField(max_length=200)
    narrative = models.TextField()

    daily_photo = models.ImageField(_("Proof of Work"), upload_to='growth_logs/%Y/%m/', null=True, blank=True)
    is_verified = models.BooleanField(default=False)

    class Meta:
        ordering = ['-date']
        verbose_name = _("Growth Log")
        verbose_name_plural = _("Growth Logs")

    def __str__(self) -> str:
        return f"{self.date} - {self.title}"


class LearningTarget(models.Model):
    """Goal-setting pipeline for future mastery targets."""
    STATUS_CHOICES = [
        ('INTERESTED', 'Interested'),
        ('LEARNING', 'Learning'),
        ('MASTERED', 'Mastered'),
    ]

    id = models.UUIDField(primary_key=True, default=uuid.uuid4, editable=False)
    profile = models.ForeignKey(VisionaryProfile, on_delete=models.CASCADE, related_name='learning_targets')

    skill_name = models.CharField(max_length=100)
    learning_motivation = models.TextField(_("The Why"), blank=True)
    progress_bar = models.PositiveIntegerField(
        _("Progress %"),
        default=0,
        validators=[MinValueValidator(0), MaxValueValidator(100)]
    )
    status = models.CharField(max_length=20, choices=STATUS_CHOICES, default='INTERESTED', db_index=True)

    def __str__(self) -> str:
        return f"{self.skill_name} ({self.progress_bar}%)"


class VisionBlock(models.Model):
    """Manifesto architecture for long-form essays."""
    id = models.UUIDField(primary_key=True, default=uuid.uuid4, editable=False)
    profile = models.ForeignKey(VisionaryProfile, on_delete=models.CASCADE, related_name='vision_blocks')
    title = models.CharField(max_length=100)
    content = models.TextField(_("Essay Content"))
    order = models.PositiveIntegerField(default=0)

    class Meta:
        ordering = ['order']


# ==============================================================================
# 3. DOMAIN: THE COMPANY (BUSINESS ENTITY)
# ==============================================================================

class Company(TimeStampedModel):
    """
    Independent Business Entity allowing decoupled management operations.
    """

    class Objective(models.TextChoices):
        BUILDING = 'BUILDING', 'Heads Down / Building'
        FUNDRAISING = 'FUNDRAISING', 'Seeking Investment'
        HIRING = 'HIRING', 'Aggressively Hiring'
        PARTNERING = 'PARTNERING', 'Seeking Co-Founders'
        SALES = 'SALES', 'Seeking B2B Clients'

    id = models.UUIDField(primary_key=True, default=uuid.uuid4, editable=False)
    slug = models.SlugField(_("Company Slug"), unique=True, db_index=True)

    # --- Corporate Metadata ---
    name = models.CharField(_("Company Name"), max_length=200, db_index=True)
    sector = models.CharField(_("Sector/Industry"), max_length=100, db_index=True)
    location = models.CharField(_("Headquarters Location"), max_length=100)
    operating_since = models.PositiveSmallIntegerField(
        null=True, blank=True,
        validators=[MinValueValidator(MIN_YEAR), MaxValueValidator(MAX_YEAR)]
    )
    mission_stmt = models.TextField(_("Mission Statement"), blank=True)

    # --- Media Assets ---
    cover_image = models.ImageField(upload_to=company_cover_path, null=True, blank=True)
    logo = models.ImageField(_("Company Logo"), upload_to=company_logo_path, null=True, blank=True)

    # --- Business Objectives ---
    is_hiring = models.BooleanField(default=False)
    looking_for = models.CharField(
        max_length=20,
        choices=Objective.choices,
        default=Objective.BUILDING,
        verbose_name=_("Current Company Objective")
    )

    class Meta:
        verbose_name = "Company"
        verbose_name_plural = "Companies"
        ordering = ['-created_at']

    def get_absolute_url(self) -> str:
        return reverse('company_public_profile', kwargs={'slug': self.slug})

    def save(self, *args: Any, **kwargs: Any) -> None:
        """Auto-generates a globally unique slug from the company name."""
        if not self.slug:
            base_slug = slugify(self.name) or "company"
            slug = base_slug
            counter = 1
            while Company.objects.filter(slug=slug).exists():
                slug = f"{base_slug}-{counter}"
                counter += 1
            self.slug = slug
        super().save(*args, **kwargs)

    def __str__(self) -> str:
        return self.name


class CompanySocialLink(TimeStampedModel):
    # Add this line
    id = models.UUIDField(primary_key=True, default=uuid.uuid4, editable=False)

    company = models.ForeignKey('profiles.Company', on_delete=models.CASCADE, related_name='socials')
    platform = models.CharField(max_length=50)
    url = models.URLField()
    order = models.PositiveIntegerField(default=0)

    class Meta:
        ordering = ['order']
        verbose_name = "Company Social Link"


class CompanyContactMethod(TimeStampedModel):
    # Add this line
    id = models.UUIDField(primary_key=True, default=uuid.uuid4, editable=False)

    company = models.ForeignKey('profiles.Company', on_delete=models.CASCADE, related_name='contacts')
    label = models.CharField(max_length=100)
    value = models.CharField(max_length=255)

    class Meta:
        verbose_name = "Company Contact"


class CompanyMember(TimeStampedModel):
    """Junction table connecting Users to Companies with strict RBAC capabilities."""

    # 🚨 REQUIRED FOR UUID MIGRATION FIX 🚨
    id = models.UUIDField(primary_key=True, default=uuid.uuid4, editable=False)

    class Role(models.TextChoices):
        OWNER = 'OWNER', _('Owner / Primary Contact')
        ADMIN = 'ADMIN', _('Administrator')
        EDITOR = 'EDITOR', _('Content Editor')
        ALUMNI = 'ALUMNI', _('Past Member (No Access)')

    company = models.ForeignKey(Company, on_delete=models.CASCADE, related_name='members')
    user = models.ForeignKey(settings.AUTH_USER_MODEL, on_delete=models.CASCADE, related_name='company_memberships')

    role = models.CharField(max_length=15, choices=Role.choices, default=Role.ADMIN)
    job_title = models.CharField(_("Job Title"), max_length=100)
    is_active = models.BooleanField(default=True)

    class Meta:
        unique_together = ('company', 'user')
        ordering = ['-role', 'user__full_name']

    def __str__(self) -> str:
        return f"{self.user.full_name} - {self.job_title} @ {self.company.name}"
class CompanyService(models.Model):
    """B2B Product and Services Catalog."""
    id = models.UUIDField(primary_key=True, default=uuid.uuid4, editable=False)
    company = models.ForeignKey(Company, on_delete=models.CASCADE, null=True, blank=True, related_name='services')

    name = models.CharField(max_length=200)
    description = models.TextField(_("Deep Explanation"))
    is_active = models.BooleanField(default=True, db_index=True)
    order = models.PositiveIntegerField(default=0)

    class Meta:
        ordering = ['order', 'name']

    def __str__(self) -> str:
        return f"{self.name} ({self.company.name if self.company else 'No Company'})"


class ServiceGalleryImage(models.Model):
    """Visual gallery representing Company Services."""
    id = models.UUIDField(primary_key=True, default=uuid.uuid4, editable=False)
    service = models.ForeignKey(CompanyService, on_delete=models.CASCADE, related_name='gallery')
    image = models.ImageField(upload_to='companies/services/gallery/')
    caption = models.CharField(max_length=200, blank=True)

    def __str__(self) -> str:
        return f"Img: {self.service.name}"


class CompanyMilestone(models.Model):
    """Narrative Corporate Timeline records."""
    id = models.UUIDField(primary_key=True, default=uuid.uuid4, editable=False)
    company = models.ForeignKey(Company, on_delete=models.CASCADE, null=True, blank=True, related_name='milestones')
    year = models.IntegerField()
    title = models.CharField(max_length=100)
    description = models.TextField()

    class Meta:
        ordering = ['-year']

    def __str__(self) -> str:
        return f"{self.year}: {self.title}"


class CompanyNews(TimeStampedModel):
    """Corporate News, Press Releases, and Update Articles."""
    id = models.UUIDField(primary_key=True, default=uuid.uuid4, editable=False)
    company = models.ForeignKey(Company, on_delete=models.CASCADE, null=True, blank=True, related_name='news_articles')

    title = models.CharField(max_length=255)
    slug = models.SlugField(max_length=255, unique=True, db_index=True)
    content = models.TextField(_("Article Content"))
    excerpt = models.TextField(_("Short Summary"), blank=True)
    cover_image = models.ImageField(upload_to='companies/news/covers/', null=True, blank=True)

    is_published = models.BooleanField(default=True, db_index=True)
    published_date = models.DateTimeField(default=timezone.now, db_index=True)

    class Meta:
        ordering = ['-published_date']
        verbose_name = "Company News"
        verbose_name_plural = "Company News"

    def __str__(self) -> str:
        return f"{self.title} - {self.company.name if self.company else 'No Company'}"


class NewsGalleryImage(models.Model):
    """Embedded gallery system for Company News Articles."""
    id = models.UUIDField(primary_key=True, default=uuid.uuid4, editable=False)
    news = models.ForeignKey(CompanyNews, on_delete=models.CASCADE, related_name='gallery')
    image = models.ImageField(upload_to='companies/news/gallery/')
    caption = models.CharField(max_length=200, blank=True)
    order = models.PositiveIntegerField(default=0)

    class Meta:
        ordering = ['order']

    def __str__(self) -> str:
        return f"Image for {self.news.title}"


# ==============================================================================
# 4. DOMAIN: THE FOUNDER CLUSTER (PERSONAL IDENTITY)
# ==============================================================================

class FounderProfile(TimeStampedModel):
    """
    Personal identity abstraction for users operating a Company.
    NOTE: The legacy 'Name Section' data preservation fields have been strictly removed.
    """
    ##"""TEMPE"""
    company_name = models.CharField(max_length=200, null=True, blank=True)
    sector = models.CharField(max_length=100, null=True, blank=True)
    location = models.CharField(max_length=100, null=True, blank=True)
    mission_stmt = models.TextField(null=True, blank=True)
    #####TEMPRO
    user = models.OneToOneField(
        settings.AUTH_USER_MODEL,
        on_delete=models.CASCADE,
        primary_key=True,
        related_name='founder_profile'
    )
    slug = models.SlugField(_("Profile Slug"), unique=True, null=True, blank=True, db_index=True)

    # --- Operational Status ---
    right_now = models.TextField(
        _("Current Focus"),
        max_length=1000,
        validators=[
            MinLengthValidator(
                200,
                message=_(
                    "Your mission details must be at least 200 characters. Share more context to attract the right people!")
            )
        ],
        null=True,
        blank=True
    )
    current_search = models.CharField(
        _("Current Objective"),
        max_length=20,
        choices=SEARCH_OPTIONS,
        default='LEARNING',
        null=True, blank=True,
        db_index=True
    )
    collaboration_status = models.CharField(
        _("Availability"),
        max_length=20,
        choices=COLLAB_CHOICES,
        default='OPEN'
    )
    # Replace the existing last_signal_update field with this:
    last_signal_update = models.DateTimeField(
        default=timezone.now,
        help_text=_("Timestamp of the latest update. Used to calculate signal decay.")
    )
    admin_rating = models.PositiveSmallIntegerField(
        _("Admin Rating"),
        default=0,
        validators=[MinValueValidator(0), MaxValueValidator(5)],
        db_index=True
    )
    is_rating_locked = models.BooleanField(
        _("Admin Rating Lock"),
        default=False,
        help_text=_("Check this to stop the AI Oracle from auto-updating this rating.")
    )
    @classmethod
    def from_db(cls, db: str, field_names: List[str], values: List[Any]) -> 'FounderProfile':
        """Overrides model instantiation to accurately capture initial states for signal decay calculations."""
        instance = super().from_db(db, field_names, values)
        if 'right_now' in field_names:
            instance._initial_right_now = instance.right_now
        if 'current_search' in field_names:
            instance._initial_current_search = instance.current_search
        if 'collaboration_status' in field_names:
            instance._initial_collaboration_status = instance.collaboration_status
        return instance

    def save(self, *args: Any, **kwargs: Any) -> None:
        """Ensures state changes trigger bandwidth updates."""
        if self.pk:
            changed = False
            if hasattr(self, '_initial_right_now') and self.right_now != getattr(self, '_initial_right_now'):
                changed = True
            if hasattr(self, '_initial_current_search') and self.current_search != getattr(self,
                                                                                           '_initial_current_search'):
                changed = True
            if hasattr(self, '_initial_collaboration_status') and self.collaboration_status != getattr(self,
                                                                                                       '_initial_collaboration_status'):
                changed = True

            if changed:
                self.last_signal_update = timezone.now()

        super().save(*args, **kwargs)

        # Reset trackers post-save
        self._initial_right_now = self.right_now
        self._initial_current_search = self.current_search
        self._initial_collaboration_status = self.collaboration_status
    @property
    def is_available(self) -> bool:
        """Determines if the founder is open to new collaborations."""
        return self.collaboration_status == 'OPEN'

    def __str__(self) -> str:
        # Resolves previous bug where __str__ broke the class structure
        return f"Founder Profile: {getattr(self.user, 'full_name', self.user.id)}"


# ==============================================================================
# 5. ASYNC SIGNAL HANDLERS (IMAGE OPTIMIZATION)
# ==============================================================================

def _perform_optimization(instance_id: Any, model_class: type, field_name: str) -> None:
    """
    Internal helper executing the heavy image optimization logic.
    Structured to permit future extraction into a Celery task without changing caller behavior.
    """
    try:
        instance = model_class.objects.get(pk=instance_id)
        image_field = getattr(instance, field_name)

        if not image_field or not hasattr(image_field, 'file'):
            return

        if not image_field.name.lower().endswith('.webp'):
            optimized = optimize_standard_image(image_field)
            if optimized:
                image_field.save(optimized.name, optimized, save=False)
                # Atomic update preventing overwrite of simultaneous text edits
                model_class.objects.filter(pk=instance.pk).update(**{field_name: image_field.name})
    except model_class.DoesNotExist:
        logger.warning(f"Optimization failed: {model_class.__name__} {instance_id} not found.")
    except Exception as e:
        logger.error(f"Image optimization error for {model_class.__name__} {instance_id}: {str(e)}")


@receiver(post_save, sender=Company)
@receiver(post_save, sender=ServiceGalleryImage)
@receiver(post_save, sender=CompanyNews)
@receiver(post_save, sender=NewsGalleryImage)
def optimize_images_async_placeholder(sender: Any, instance: Any, created: bool, **kwargs: Any) -> None:
    """
    Intercepts Media uploads to run optimizations post-commit safely.
    (Removed FounderProfile target fields as part of the Name Section removal requirements).
    """
    target_fields = []

    if sender in [ServiceGalleryImage, NewsGalleryImage]:
        target_fields.append('image')
    elif sender == CompanyNews:
        target_fields.append('cover_image')
    elif sender == Company:
        target_fields.append('cover_image')
        target_fields.append('logo')

    for field in target_fields:
        if getattr(instance, field, None):
            transaction.on_commit(
                lambda f=field: _perform_optimization(instance.pk, sender, f)
            )