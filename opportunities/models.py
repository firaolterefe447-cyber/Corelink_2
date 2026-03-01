# opportunities/models.py

import uuid
from django.db import models
from django.db.models import F
from django.conf import settings
from django.utils import timezone
from django.utils.text import slugify
from django.utils.translation import gettext_lazy as _
from django.core.exceptions import ValidationError

from core.models import TimeStampedModel


class Skill(TimeStampedModel):
    """
    Taxonomy for matching.
    Future-proofed with AI Aliases so the system knows 'ReactJS' == 'React'.
    """
    id = models.UUIDField(primary_key=True, default=uuid.uuid4, editable=False)
    name = models.CharField(max_length=50, unique=True)
    slug = models.SlugField(max_length=50, unique=True, blank=True)

    # 🤖 AI Readiness: Store synonyms or vector embeddings without altering schema
    ai_aliases = models.JSONField(default=list, blank=True, help_text="e.g.,['VueJS', 'Vue.js']")
    category = models.CharField(max_length=50, blank=True, null=True, help_text="e.g., 'Engineering', 'Design'")

    def save(self, *args, **kwargs):
        if not self.slug:
            self.slug = slugify(self.name)
        super().save(*args, **kwargs)

    def __str__(self) -> str:
        return self.name


import uuid
from django.db import models
from django.utils.translation import gettext_lazy as _
from django.utils import timezone
from django.utils.text import slugify
from django.core.exceptions import ValidationError
from django.db.models import F
from django.conf import settings

# Make sure to import your Skill model here
# from your_app.models import Skill

class JobPost(TimeStampedModel):
    """
    The Master Opportunity Model.
    Highly flexible to support Admin Rapid-Seeding, Bounties, and AI Matching.
    """

    class JobType(models.TextChoices):
        FULL_TIME = 'FULL_TIME', _('Full-Time Role')
        PART_TIME = 'PART_TIME', _('Part-Time Role')
        INTERNSHIP = 'INTERNSHIP', _('Internship')
        CONTRACT = 'CONTRACT', _('Freelance / Contract')
        GIG = 'GIG', _('Gig / Quick Task')
        CHALLENGE = 'CHALLENGE', _('Business Challenge')
        ADVISORY = 'ADVISORY', _('Advisory / Mentorship')
        VOLUNTEER = 'VOLUNTEER', _('Volunteer / Social Impact')
        COFOUNDER = 'COFOUNDER', _('Co-Founder')

    class Status(models.TextChoices):
        DRAFT = 'DRAFT', _('Draft')
        PENDING = 'PENDING', _('Pending Approval')
        ACTIVE = 'ACTIVE', _('Live')
        CLOSED = 'CLOSED', _('Closed')
        REJECTED = 'REJECTED', _('Rejected')

    class ExperienceLevel(models.TextChoices):
        STUDENT = 'STUDENT', _('Student / Intern')
        ENTRY = 'ENTRY', _('Entry Level / Junior')
        MID = 'MID', _('Mid Level')
        SENIOR = 'SENIOR', _('Senior Level')
        LEAD = 'LEAD', _('Lead / Manager')
        EXECUTIVE = 'EXECUTIVE', _('Executive / Director')
        ANY = 'ANY', _('Any Level / Not Applicable')

    id = models.UUIDField(primary_key=True, default=uuid.uuid4, editable=False)
    slug = models.SlugField(max_length=255, unique=True, blank=True)

    # --- 1. SOURCE & ATTRIBUTION (Flexible) ---
    posted_by = models.ForeignKey(
        settings.AUTH_USER_MODEL, on_delete=models.SET_NULL, null=True, blank=True, related_name='created_opportunities'
    )
    company = models.ForeignKey(
        'profiles.Company', on_delete=models.CASCADE, related_name='opportunities', null=True, blank=True
    )
    is_official_admin_post = models.BooleanField(default=False)

    # EXTERNAL POST HANDLING (For Cold Start Seeding)
    is_external = models.BooleanField(default=False, help_text="Is this an outside application?")
    external_url = models.URLField(max_length=500, blank=True, null=True, help_text="Optional link to external application.")
    external_company_name = models.CharField(max_length=200, blank=True)
    external_company_logo = models.ImageField(upload_to='opportunities/logos/', null=True, blank=True)
    source_name = models.CharField(max_length=100, blank=True, help_text="e.g. 'Telegram', 'EthioJobs'")

    # --- 2. CONTENT ---
    title = models.CharField(max_length=200)
    description = models.TextField(_("The Mission Narrative"), blank=True, help_text="Markdown supported.")
    cover_image = models.ImageField(upload_to='opportunities/covers/', null=True, blank=True)

    # --- 3. LOGIC & METADATA (Flexible Defaults) ---
    job_type = models.CharField(max_length=20, choices=JobType.choices, default=JobType.FULL_TIME)
    level = models.CharField(
        max_length=20,
        choices=ExperienceLevel.choices,
        null=True,
        blank=True,
        help_text="Optional: Leave blank if not applicable or posting in bulk."
    )
    status = models.CharField(max_length=20, choices=Status.choices, default=Status.PENDING)
    published_at = models.DateTimeField(null=True, blank=True)

    # Location (Made optional for maximum flexibility)
    location = models.CharField(max_length=100, blank=True, null=True, default="Addis Ababa")
    is_remote = models.BooleanField(default=False)

    # Financials (Optional)
    compensation_text = models.CharField(max_length=100, blank=True)
    salary_min = models.DecimalField(max_digits=10, decimal_places=2, null=True, blank=True)
    salary_max = models.DecimalField(max_digits=10, decimal_places=2, null=True, blank=True)

    # Deadlines (Defaults to Open Ended to prevent Admin errors during fast seeding)
    # --- Deadlines (Ultra-Flexible Hybrid Approach) ---
    deadline_date = models.DateField(
        null=True, blank=True,
        help_text="Specific date for calendar sorting (Optional)."
    )
    deadline_text = models.CharField(
        max_length=150, blank=True,
        help_text="Free text if date is unknown, e.g., 'Rolling basis', 'End of month'."
    )
    is_open_ended = models.BooleanField(
        default=True,
        help_text="Check if this job has no deadline."
    )

    # --- 4. THE CORELINK INNOVATION (Challenge Mode) ---
    requires_challenge = models.BooleanField(default=False)
    challenge_description = models.TextField(blank=True,
                                             help_text="e.g. 'Attach a project where you used React hooks.'")

    # --- 5. SKILLS & METRICS ---
    required_skills = models.ManyToManyField('Skill', blank=True, related_name='opportunities')
    views_count = models.PositiveIntegerField(default=0)
    applications_count = models.PositiveIntegerField(default=0)

    # 🤖 6. AI & FUTURE READINESS ---
    ai_metadata = models.JSONField(
        default=dict, blank=True,
        help_text="Store vector embedding IDs, auto-generated summaries, and semantic search data here."
    )

    class Meta:
        ordering = ['-published_at', '-created_at']
        indexes = [
            models.Index(fields=['status', 'published_at']),
            models.Index(fields=['job_type', 'is_remote']),
            models.Index(fields=['level']), # Added index for faster filtering by level
            models.Index(fields=['deadline_date']),
        ]

    def save(self, *args, **kwargs):
        # Auto-generate SEO friendly Slug
        if not self.slug:
            base_slug = slugify(self.title)
            short_id = str(self.id).split('-')[0]
            self.slug = f"{base_slug}-{short_id}"

        # Auto-set published_at when status changes to ACTIVE
        if self.status == self.Status.ACTIVE and not self.published_at:
            self.published_at = timezone.now()

        super().save(*args, **kwargs)

    def clean(self):
        """Smart validation with auto-correction for seamless UX."""
        super().clean()
        errors =[]
        row_id = self.title if self.title else "New Job"

        # ---------------------------------------------------------
        # 🧠 SMART DEADLINE RESOLUTION (Zero-Friction UX)
        # ---------------------------------------------------------
        # If the user provides a Date OR Text, it is NOT open-ended.
        if self.deadline_date or self.deadline_text:
            self.is_open_ended = False

        # If they left EVERYTHING blank, instead of throwing an error,
        # we just quietly assume it's open-ended so they can keep moving.
        elif not self.deadline_date and not self.deadline_text:
            self.is_open_ended = True

        # ---------------------------------------------------------
        # Standard Validations
        # ---------------------------------------------------------
        # Removed the external_url required validation block so URLs are now optional
        # even when is_external=True

        if self.requires_challenge and not self.challenge_description:
            errors.append(f"[{row_id}] Challenge missing: Please describe the challenge requirements.")

        if self.salary_min and self.salary_max and self.salary_min > self.salary_max:
            errors.append(f"[{row_id}] Salary Error: Minimum salary cannot be greater than maximum.")

        # Only raise errors if there are any left
        if errors:
            raise ValidationError(errors)

    def _smart_raise(self, field_name, message):
        """Internal helper to prevent ValueError in Admin partial updates (like list_editable)."""
        excluded = getattr(self, '_validation_exclusions', set())
        if field_name not in excluded:
            raise ValidationError({field_name: message})

    def increment_view(self):
        """Thread-safe way to update views in production."""
        JobPost.objects.filter(pk=self.pk).update(views_count=F('views_count') + 1)
        self.refresh_from_db(fields=['views_count'])

    def __str__(self) -> str:
        return f"{self.title} @ {self.get_company_name()}"

    def get_company_name(self):
        if self.company:
            return self.company.name
        return self.external_company_name or "Unknown Entity"

    def get_company_logo(self):
        if self.company and self.company.logo:
            return self.company.logo.url
        if self.external_company_logo:
            return self.external_company_logo.url
        return None

    @property
    def attribution_type(self):
        if self.is_official_admin_post:
            return "ADMIN"
        elif self.company:
            return "COMPANY"
        return "USER"
class JobApplication(TimeStampedModel):
    """
    The Gravity Link. Connects a User to an Opportunity.
    """

    class Status(models.TextChoices):
        LINKED = 'LINKED', _('Linked')
        VIEWED = 'VIEWED', _('Recruiter Viewed')
        SHORTLISTED = 'SHORTLISTED', _('Shortlisted')
        INTERVIEW = 'INTERVIEW', _('Interview')
        REJECTED = 'REJECTED', _('Not a Fit')
        HIRED = 'HIRED', _('Hired')

    id = models.UUIDField(primary_key=True, default=uuid.uuid4, editable=False)
    job = models.ForeignKey(JobPost, on_delete=models.CASCADE, related_name='applications')
    applicant = models.ForeignKey(settings.AUTH_USER_MODEL, on_delete=models.CASCADE, related_name='job_applications')

    cover_note = models.TextField(max_length=2000, blank=True, help_text="The 'Why Me' pitch.")

    # THE CORE LINK INNOVATION: Proof of Work
    attached_project = models.ForeignKey(
        'profiles.Project',
        on_delete=models.SET_NULL,
        null=True, blank=True,
        help_text="The specific portfolio item that proves competence."
    )

    status = models.CharField(max_length=20, choices=Status.choices, default=Status.LINKED)

    # 🤖 AI Match Logic
    match_score = models.FloatField(default=0.0, help_text="AI Compatibility Score (0-100)")
    ai_analysis = models.JSONField(
        default=dict, blank=True,
        help_text="Store AI reasoning here (e.g. {'strengths': ['Python', 'Django'], 'weaknesses': ['AWS']})"
    )

    class Meta:
        unique_together = ('job', 'applicant')
        ordering = ['-match_score', '-created_at']
        indexes = [
            models.Index(fields=['job', 'status']),
            models.Index(fields=['applicant', 'status']),
        ]

    def clean(self):
        if self.job.requires_challenge and not self.attached_project:
            raise ValidationError({'attached_project': _('This role requires you to attach a project/proof of work.')})

    def save(self, *args, **kwargs):
        is_new = self._state.adding
        super().save(*args, **kwargs)

        # Safely increment application count on the job
        if is_new:
            JobPost.objects.filter(pk=self.job.pk).update(applications_count=F('applications_count') + 1)

    def __str__(self) -> str:
        return f"{self.applicant.get_full_name() or self.applicant.username} -> {self.job.title}"