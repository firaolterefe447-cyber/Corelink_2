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
from django.utils import timezone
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

def founder_logo_path(instance, filename: str) -> str:
    """Generates path for Company Logos: public/logos/<pk>/<random>.<ext>"""
    ext = filename.split('.')[-1]
    return f"public/logos/{instance.pk}/{uuid.uuid4().hex[:12]}.{ext}"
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
def news_cover_path(instance, filename):
    # file will be uploaded to MEDIA_ROOT/founder_<id>/news/covers/<filename>
    return f'founder_{instance.founder.user.id}/news/covers/{filename}'

def news_gallery_path(instance, filename):
    # file will be uploaded to MEDIA_ROOT/founder_<id>/news/gallery/<filename>
    return f'founder_{instance.news.founder.user.id}/news/gallery/{filename}'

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
    right_now = models.TextField(
        _("Current Focus"),
        # max_length is optional for TextField but helps with validation
        max_length=500,
        null=True, blank=True,
        help_text=_(
            "What specific task or project are you tackling this week? "
            "Examples: 'Studying for MCAT Finals,' 'Building a React portfolio,' "
            "or 'Preparing for the National Science Fair.'"
        )
    )

    SEARCH_OPTIONS = [
        ('INTERN', _('Looking for an Internship')),
        ('FUNDING', _('Looking for Funding')),
        ('STARTUP', _('Looking for a Startup Team')),
        ('PROJECT', _('Looking for a Project to join')),
        ('MINDSET', _('Looking to meet people with the same mindset')),
        ('LEARNING', _('Just focusing on Studying')),
        ('FULL_TIME', _('Looking for a Full-time Job')),
        ('PART_TIME', _('Looking for a Part-time Job')),
    ]

    current_search = models.CharField(
        _("Current Objective"),
        max_length=20,
        choices=SEARCH_OPTIONS,
        default='LEARNING',
        null=True, blank=True,
        db_index=True,
        help_text=_(
            "Select your primary goal. This helps us suggest the right collaborators, "
            "mentors, or opportunities for you. Be honest about what you need most today."
        )
    )
    last_signal_update = models.DateTimeField(
        auto_now=True,
        help_text="Timestamp of the latest update. Used to calculate signal decay."
    )

    # 2. THE BANDWIDTH (The Traffic Light)
    # This prevents busy students from getting spammed.
    COLLAB_CHOICES = [
        ('OPEN', '🟢 Open to Collaborate'),
        ('BUSY', '🟡 Deep Work (Slow Response)'),
        ('CLOSED', '🔴 Not Accepting Requests'),
    ]
    collaboration_status = models.CharField(
        _("Availability"),
        max_length=20,
        choices=COLLAB_CHOICES,
        default='OPEN',
        help_text="Are you currently available to take on new projects or teammates?"
    )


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

# ==============================================================================
# SECTION 1: THE VISIONARY PROFILE (CORE ENTITY)
# ==============================================================================

from django.utils import timezone

from django.conf import settings
from django.db import models
from django.core.validators import MinValueValidator, MaxValueValidator
from django.db.models import Q, CheckConstraint
from django.utils import timezone
from django.utils.text import slugify
from django.utils.translation import gettext_lazy as _


# Assuming TimeStampedModel is defined elsewhere in your project
from django.db import models
from django.conf import settings
from django.utils import timezone
from django.utils.text import slugify
from django.utils.translation import gettext_lazy as _
from django.core.validators import MinValueValidator, MaxValueValidator
from django.db.models import CheckConstraint, Q


# Assuming TimeStampedModel is imported from your core/mixins
# from core.models import TimeStampedModel

class VisionaryProfile(TimeStampedModel):
    """
    This is the central model for the 'Visionary' user role.
    It acts as the bridge between the Authentication User model and the
    HTML Application Form.

    **Robustness Features:**
    - OneToOne relationship ensures 1 profile per user.
    - SlugField ensures pretty URLs (e.g., /profile/abebe-bikila).
    - Database Constraints protect rating integrity.
    """

    user = models.OneToOneField(
        settings.AUTH_USER_MODEL,
        on_delete=models.CASCADE,
        primary_key=True,
        related_name='visionary_profile',
        help_text=_("The authentication account associated with this profile.")
    )

    # --------------------------------------------------------------------------
    # A. IDENTITY & ACADEMIC STATUS (Matches HTML Application Form)
    # --------------------------------------------------------------------------

    institution = models.CharField(
        _("Institution / School"),
        max_length=200,
        db_index=True,
        null=True, blank=True,
        help_text=_("Type the name of your university, school, or write 'Self-Taught' if independent.")
    )

    current_title = models.CharField(
        max_length=100,
        null=True, blank=True,
        help_text="Example: '3rd Year Computer Science Student', 'High School Student', or 'Medical Student'."
    )

    field_of_interest = models.CharField(
        _("Primary Interest"),
        max_length=100,
        null=True, blank=True,
        db_index=True,
        help_text=_(
            "The specific field you are exploring. E.g., 'Public Health', 'FinTech', "
            "'Web Development', or 'Graphic Design'."
        )
    )

    location = models.CharField(
        _("Location"),
        max_length=100,
        db_index=True,
        null=True, blank=True,
        help_text=_(
            "The city or town where you are currently based. This helps us connect you "
            "with peers in your area. Examples: 'Addis Ababa', 'Bahir Dar', 'Jimma', or 'Adama'."
        )
    )

    # --------------------------------------------------------------------------
    # B. NARRATIVE & VISION (The "Soul" of the Profile)
    # --------------------------------------------------------------------------

    bio_narrative = models.TextField(
        _("Long-term Goal"),
        blank=True,
        help_text=_(
            "Who do you intend to become and what impact do you want to make in your field? "
            "Describe your ultimate professional destination and the legacy you are building. "
            "Be specific about the problems you want to solve."
        )
    )

    headline = models.CharField(
        _("Professional Headline"),
        max_length=150,
        null=True, blank=True,
        help_text=_(
            "Summarize your mission in one powerful sentence. "
            "Examples: 'Aspiring Surgeon dedicated to rural healthcare,' "
            "'Full-stack Developer building scalable fintech solutions,' or "
            "'Grade 12 student exploring the intersection of AI and Ethics.'"
        )
    )

    right_now = models.TextField(
        _("Current Focus"),
        max_length=500,
        null=True, blank=True,
        help_text=_(
            "What specific task or project are you tackling this week? "
            "Examples: 'Studying for MCAT Finals,' 'Building a React portfolio,' "
            "or 'Preparing for the National Science Fair.'"
        )
    )

    SEARCH_OPTIONS = [
        ('INTERN', _('Looking for an Internship')),
        ('FUNDING', _('Looking for Funding')),
        ('STARTUP', _('Looking for a Startup Team')),
        ('PROJECT', _('Looking for a Project to join')),
        ('MINDSET', _('Looking to meet people with the same mindset')),
        ('LEARNING', _('Just focusing on Studying')),
        ('FULL_TIME', _('Looking for a Full-time Job')),
        ('PART_TIME', _('Looking for a Part-time Job')),
    ]

    current_search = models.CharField(
        _("Current Objective"),
        max_length=20,
        choices=SEARCH_OPTIONS,
        default='LEARNING',
        null=True, blank=True,
        db_index=True,
        help_text=_(
            "Select your primary goal. This helps us suggest the right collaborators, "
            "mentors, or opportunities for you. Be honest about what you need most today."
        )
    )

    last_signal_update = models.DateTimeField(
        default=timezone.now,
        help_text="Timestamp of the latest update. Used to calculate signal decay."
    )

    COLLAB_CHOICES = [
        ('OPEN', '🟢 Open to Collaborate'),
        ('BUSY', '🟡 Deep Work (Slow Response)'),
        ('CLOSED', '🔴 Not Accepting Requests'),
    ]

    collaboration_status = models.CharField(
        _("Availability"),
        max_length=20,
        choices=COLLAB_CHOICES,
        default='OPEN',
        help_text="Are you currently available to take on new projects or teammates?"
    )

    admin_rating = models.PositiveSmallIntegerField(
        _("Admin Rating"),
        default=0,
        validators=[MinValueValidator(0), MaxValueValidator(5)],
        db_index=True,
        help_text=_("Internal rating (0-5) based on profile quality and consistency.")
    )

    slug = models.SlugField(
        _("Profile URL Slug"),
        max_length=255,
        unique=True,
        blank=True,
        null=True,
        db_index=True,
        help_text=_("Auto-generated URL identifier (e.g. 'abebe-bikila'). Securely unique.")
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

    # ✅ FIXED: Use from_db instead of __init__ to prevent recursion on deferred queries
    @classmethod
    def from_db(cls, db, field_names, values):
        instance = super().from_db(db, field_names, values)
        # Only set initial trackers if the fields were actually loaded from the database
        if 'right_now' in field_names:
            instance._initial_right_now = instance.right_now
        if 'current_search' in field_names:
            instance._initial_current_search = instance.current_search
        if 'collaboration_status' in field_names:
            instance._initial_collaboration_status = instance.collaboration_status
        return instance

    def save(self, *args, **kwargs):
        """
        Overridden save method to ensure:
        1. ONLY update last_signal_update if right_now, current_search, OR collaboration_status changed
        2. Slugs are auto-generated and unique
        """

        # ✅ FIXED LOGIC: Safely check for changes only on existing instances
        if self.pk:
            changed = False
            if hasattr(self, '_initial_right_now') and self.right_now != self._initial_right_now:
                changed = True
            if hasattr(self, '_initial_current_search') and self.current_search != self._initial_current_search:
                changed = True
            if hasattr(self,
                       '_initial_collaboration_status') and self.collaboration_status != self._initial_collaboration_status:
                changed = True

            if changed:
                self.last_signal_update = timezone.now()

        # ORIGINAL SLUG LOGIC
        if not self.slug:
            base_name = "user"

            if self.user:
                if hasattr(self.user, 'full_name') and self.user.full_name:
                    base_name = self.user.full_name
                elif hasattr(self.user, 'get_full_name') and self.user.get_full_name():
                    base_name = self.user.get_full_name()
                elif hasattr(self.user, 'phone_number') and self.user.phone_number:
                    base_name = f"user-{str(self.user.phone_number)[-4:]}"
                elif self.user.username:
                    base_name = self.user.username

            base_slug = slugify(base_name)
            slug = base_slug
            counter = 1

            while VisionaryProfile.objects.filter(slug=slug).exclude(pk=self.pk).exists():
                slug = f"{base_slug}-{counter}"
                counter += 1

            self.slug = slug

        super().save(*args, **kwargs)

        # ✅ FIXED: Reset trackers after a successful save so subsequent saves in the same request work correctly
        self._initial_right_now = self.right_now
        self._initial_current_search = self.current_search
        self._initial_collaboration_status = self.collaboration_status

    def __str__(self) -> str:
        user_display = str(self.user.pk)
        if hasattr(self.user, 'full_name'):
            user_display = self.user.full_name
        elif hasattr(self.user, 'username'):
            user_display = self.user.username

        return f"Profile: {user_display}"

class Certification(models.Model):
    """
    **Certificates & Credentials.**
    Stores PDF or Image proofs of the user's achievements and their reflections.
    """
    id = models.UUIDField(primary_key=True, default=uuid.uuid4, editable=False)

    profile = models.ForeignKey(
        VisionaryProfile,
        on_delete=models.CASCADE,
        related_name='certifications',
        db_index=True
    )

    name = models.CharField(_("Certificate Name"), max_length=200, null=True, blank=True)
    issuing_organization = models.CharField(_("Organization"), max_length=200, null=True, blank=True)

    # --- New Reflection Fields ---
    learning_reflection = models.TextField(
        _("Learning Reflection"),
        null=True, blank=True,
        help_text=_("Describe what you learned and how it contributed to your growth.")
    )

    key_takeaways = models.CharField(
        _("Key Takeaways"),
        max_length=500,
        null=True, blank=True,
        help_text=_("A short summary or bullet points of core skills.")
    )
    # -----------------------------

    certificate_file = models.FileField(
        _("Certificate File"),
        upload_to='certs/%Y/',
        null=True, blank=True,
        help_text=_("Upload proof as PDF or Image.")
    )

    issue_date = models.DateField(_("Date Issued"), null=True, blank=True)
    certificate_link = models.URLField(_("Credential URL"), null=True, blank=True)

    class Meta:
        ordering = ['-issue_date']
        verbose_name = _("Certification")
        verbose_name_plural = _("Certifications")

    def __str__(self):
        return self.name or "Untitled Certificate"
class Project(models.Model):
    """
    **Project Portfolio.**
    Showcases the practical work user has done.
    """
    id = models.UUIDField(primary_key=True, default=uuid.uuid4, editable=False)

    profile = models.ForeignKey(
        VisionaryProfile,
        on_delete=models.CASCADE,
        related_name='projects'
    )

    name = models.CharField(_("Project Title"), max_length=200, null=True, blank=True)
    problem = models.TextField(_("Problem Statement"), null=True, blank=True)
    solution = models.TextField(_("My Solution"), null=True, blank=True)
    link = models.URLField(_("Live Link / GitHub"), null=True, blank=True)
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        ordering = ['-created_at']

    def __str__(self):
        return self.name or "Untitled Project"


class ProjectImage(models.Model):
    """
    **Project Gallery.**
    Allows multiple screenshots per project.
    """
    project = models.ForeignKey(
        Project,
        on_delete=models.CASCADE,
        related_name='gallery'
    )
    file = models.ImageField(upload_to='projects/')
    caption = models.CharField(max_length=150, blank=True)


class GrowthLog(models.Model):
    """
    **Daily Growth Journal (Table 15).**
    Tracks daily habits, learning progress, and work consistency.
    Includes support for "Daily Photo" (e.g. screenshot of code).
    """
    LOG_TYPES = [
        ('LEARNING', _('Study/Learning')),
        ('WORK', _('Project Work')),
        ('LIFE', _('Personal/Habits')),
    ]

    id = models.UUIDField(primary_key=True, default=uuid.uuid4, editable=False)

    profile = models.ForeignKey(
        VisionaryProfile,
        on_delete=models.CASCADE,
        related_name='growth_logs'
    )

    # Auto-set the date, but allow editing if needed, indexed for calendar views
    date = models.DateField(auto_now_add=True, db_index=True)

    category = models.CharField(
        max_length=20,
        choices=LOG_TYPES,
        default='LEARNING',
        db_index=True
    )

    title = models.CharField(max_length=200)
    narrative = models.TextField()

    daily_photo = models.ImageField(
        _("Proof of Work"),
        upload_to='growth_logs/%Y/%m/',
        null=True, blank=True
    )

    is_verified = models.BooleanField(
        default=False,
        help_text=_("Admin check to confirm valid entry.")
    )

    class Meta:
        ordering = ['-date']
        verbose_name = _("Growth Log")
        verbose_name_plural = _("Growth Logs")

    def __str__(self):
        return f"{self.date} - {self.title}"


# ==============================================================================
# SECTION 4: SKILLS & MANIFESTOS (LEGACY/SUPPORT)
# ==============================================================================

class LearningTarget(models.Model):
    """
    **Skills Tracker.**
    Simple list of skills the user wants to master.
    """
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

    status = models.CharField(
        max_length=20,
        choices=STATUS_CHOICES,
        default='INTERESTED',
        db_index=True
    )

    def __str__(self):
        return f"{self.skill_name} ({self.progress_bar}%)"


class VisionBlock(models.Model):
    """
    **Table 16: Manifestos.**
    Allows users to write essays or block-based content on their profile.
    """
    id = models.UUIDField(primary_key=True, default=uuid.uuid4, editable=False)
    profile = models.ForeignKey(VisionaryProfile, on_delete=models.CASCADE, related_name='vision_blocks')

    title = models.CharField(max_length=100)
    content = models.TextField(_("Essay Content"))
    order = models.PositiveIntegerField(default=0)

    class Meta:
        ordering = ['order']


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
    job_title = models.CharField(_("Job Title"), max_length=100, blank=True, null=True)

    # OPTIMIZATION: SmallInteger for years (1900-2100 fits easily)
    operating_since = models.PositiveSmallIntegerField(
        null=True,
        blank=True,
        validators=[MinValueValidator(MIN_YEAR), MaxValueValidator(MAX_YEAR)]
    )
    mission_stmt = models.TextField(blank=True)
    cover_image = models.ImageField(upload_to=founder_cover_path, null=True, blank=True)
    logo = models.ImageField(
        _("Company Logo"),
        upload_to=founder_logo_path,
        null=True,
        blank=True,
        help_text="Upload a square image (PNG or JPG) for best results."
    )
    right_now = models.TextField(
        _("Current Focus"),
        # max_length is optional for TextField but helps with validation
        max_length=500,
        null=True, blank=True,
        help_text=_(
            "What specific task or project are you tackling this week? "
            "Examples: 'Studying for MCAT Finals,' 'Building a React portfolio,' "
            "or 'Preparing for the National Science Fair.'"
        )
    )

    SEARCH_OPTIONS = [
        ('INTERN', _('Looking for an Internship')),
        ('FUNDING', _('Looking for Funding')),
        ('STARTUP', _('Looking for a Startup Team')),
        ('PROJECT', _('Looking for a Project to join')),
        ('MINDSET', _('Looking to meet people with the same mindset')),
        ('LEARNING', _('Just focusing on Studying')),
        ('FULL_TIME', _('Looking for a Full-time Job')),
        ('PART_TIME', _('Looking for a Part-time Job')),
    ]

    current_search = models.CharField(
        _("Current Objective"),
        max_length=20,
        choices=SEARCH_OPTIONS,
        default='LEARNING',
        null=True, blank=True,
        db_index=True,
        help_text=_(
            "Select your primary goal. This helps us suggest the right collaborators, "
            "mentors, or opportunities for you. Be honest about what you need most today."
        )
    )
    last_signal_update = models.DateTimeField(
        auto_now=True,
        help_text="Timestamp of the latest update. Used to calculate signal decay."
    )

    # 2. THE BANDWIDTH (The Traffic Light)
    COLLAB_CHOICES = [
        ('OPEN', '🟢 Open to Collaborate'),
        ('BUSY', '🟡 Deep Work (Slow Response)'),
        ('CLOSED', '🔴 Not Accepting Requests'),
    ]
    collaboration_status = models.CharField(
        _("Availability"),
        max_length=20,
        choices=COLLAB_CHOICES,
        default='OPEN',
        help_text="Are you currently available to take on new projects or teammates?"
    )

    is_hiring = models.BooleanField(
        default=False,
        help_text="Activates the 'Hiring Beacon' on your dashboard and public profile."
    )

    class Objective(models.TextChoices):
        BUILDING = 'BUILDING', 'Heads Down / Building'
        FUNDRAISING = 'FUNDRAISING', 'Seeking Investment'
        HIRING = 'HIRING', 'Aggressively Hiring'
        PARTNERING = 'PARTNERING', 'Seeking Co-Founders'
        SALES = 'SALES', 'Seeking B2B Clients'

    looking_for = models.CharField(
        max_length=20,
        choices=Objective.choices,
        default=Objective.BUILDING,
        verbose_name="Current Objective"
    )

    def __str__(self):
        return self.company_name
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

    class Meta:
        ordering = ['order', 'name']

    def __str__(self):
        return f"{self.name} ({self.founder.company_name})"


class ServiceGalleryImage(models.Model):
    """
    Table 19: Gallery for Services.
    """
    id = models.UUIDField(primary_key=True, default=uuid.uuid4, editable=False)
    service = models.ForeignKey(CompanyService, on_delete=models.CASCADE, related_name='gallery')
    image = models.ImageField(upload_to=service_gallery_path)
    caption = models.CharField(max_length=200, blank=True)

    def __str__(self):
        return f"Img: {self.service.name}"


class CompanyMilestone(models.Model):
    """
    Table 20: Narrative Timeline.
    """
    id = models.UUIDField(primary_key=True, default=uuid.uuid4, editable=False)
    profile = models.ForeignKey(FounderProfile, on_delete=models.CASCADE, related_name='milestones')
    year = models.IntegerField()
    title = models.CharField(max_length=100)
    description = models.TextField()

    class Meta:
        ordering = ['-year']

    def __str__(self):
        return f"{self.year}: {self.title}"


# ==============================================================================
# 3.1 SUB-DOMAIN: NEWS & UPDATES
# ==============================================================================

class CompanyNews(TimeStampedModel):
    """
    Table 21: Company News / Blog / Press Releases.
    """
    id = models.UUIDField(primary_key=True, default=uuid.uuid4, editable=False)
    founder = models.ForeignKey(
        FounderProfile,
        on_delete=models.CASCADE,
        related_name='news_articles'
    )

    title = models.CharField(max_length=255)
    slug = models.SlugField(max_length=255, unique=True, db_index=True)

    content = models.TextField(_("Article Content"))
    excerpt = models.TextField(_("Short Summary"), blank=True, help_text="Text shown in the news list view")

    # Uses the news_cover_path helper defined at the top of your file
    cover_image = models.ImageField(upload_to=news_cover_path, null=True, blank=True)

    # Publishing Controls
    is_published = models.BooleanField(default=True, db_index=True)
    published_date = models.DateTimeField(
        default=timezone.now,
        db_index=True,
        help_text="Used for sorting the news feed"
    )

    class Meta:
        ordering = ['-published_date']
        verbose_name = "Company News"
        verbose_name_plural = "Company News"

    def __str__(self):
        return f"{self.title} - {self.founder.company_name}"


class NewsGalleryImage(models.Model):
    """
    Table 22: Gallery for specific News Articles (e.g., Event photos).
    """
    id = models.UUIDField(primary_key=True, default=uuid.uuid4, editable=False)
    news = models.ForeignKey(
        CompanyNews,
        on_delete=models.CASCADE,
        related_name='gallery'
    )
    # Uses the news_gallery_path helper defined at the top of your file
    image = models.ImageField(upload_to=news_gallery_path)
    caption = models.CharField(max_length=200, blank=True)
    order = models.PositiveIntegerField(default=0, help_text="Order to display images")

    class Meta:
        ordering = ['order']

    def __str__(self):
        return f"Image for {self.news.title}"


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
@receiver(post_save, sender=CompanyNews)  # NEW: Added
@receiver(post_save, sender=NewsGalleryImage)  # NEW: Added
def optimize_images_async_placeholder(sender, instance, created, **kwargs):
    """
    Handles image optimization robustly.
    Uses transaction.on_commit to ensure the DB row exists before processing starts.
    """

    # Determine the field name based on the sender model
    target_field = 'image'  # Default for galleries

    if sender == FounderProfile or sender == CompanyNews:
        target_field = 'cover_image'

    # Only schedule if the field actually has data
    if getattr(instance, target_field, None):
        # transaction.on_commit is CRITICAL for Hahu/Postgres.
        transaction.on_commit(
            lambda: _perform_optimization(instance.pk, sender, target_field)
        )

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