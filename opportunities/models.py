# opportunities/models.py

import uuid
from django.db import models
from django.conf import settings
from django.utils.translation import gettext_lazy as _

from core.models import TimeStampedModel


class Skill(TimeStampedModel):
    """
    Taxonomy for AI matching. 
    Users and Jobs will both link to these for exact math overlaps later.
    """
    id = models.UUIDField(primary_key=True, default=uuid.uuid4, editable=False)
    name = models.CharField(max_length=50, unique=True, db_index=True)

    def __str__(self) -> str:
        return self.name


class JobPost(TimeStampedModel):
    """
    The Gravity Well. Represents any opportunity: Job, Gig, Mentorship, or Bounty.
    """

    class JobType(models.TextChoices):
        FULL_TIME = 'FULL_TIME', _('Full-Time Role')
        PART_TIME = 'PART_TIME', _('Part-Time Role')
        CONTRACT = 'CONTRACT', _('Freelance / Contract')
        INTERNSHIP = 'INTERNSHIP', _('Internship / Mentorship')
        BOUNTY = 'BOUNTY', _('Micro-Task / Bounty')
        COLLAB = 'COLLAB', _('Peer Collaboration / Study')
        CHALLENGE = 'CHALLENGE', _('Business Challenge to Solve')

    class Status(models.TextChoices):
        DRAFT = 'DRAFT', _('Draft')
        PENDING = 'PENDING', _('🟡 Pending Admin Approval')
        ACTIVE = 'ACTIVE', _('🟢 Live & Active')
        REJECTED = 'REJECTED', _('🔴 Rejected')
        CLOSED = 'CLOSED', _('🔒 Filled / Closed')

    id = models.UUIDField(primary_key=True, default=uuid.uuid4, editable=False)

    # --- 1. ATTRIBUTION (WHO POSTED IT?) ---
    # The actual user who clicked "Submit"
    posted_by = models.ForeignKey(
        settings.AUTH_USER_MODEL, on_delete=models.CASCADE, related_name='created_opportunities'
    )
    # If they are acting on behalf of a company, this is filled. If null, it's a personal post.
    company = models.ForeignKey(
        'profiles.Company', on_delete=models.CASCADE, related_name='opportunities', null=True, blank=True
    )
    # If the CoreLink Admin posted it directly for the platform
    is_official_admin_post = models.BooleanField(default=False)

    # --- 2. VISUALS & CONTENT ---
    title = models.CharField(max_length=200, db_index=True)
    cover_image = models.ImageField(
        upload_to='opportunities/covers/',
        null=True, blank=True,
        help_text="Visual banner. Text description will overlay or sit below this."
    )
    description = models.TextField(_("The Mission Narrative"))

    # --- 3. METADATA ---
    job_type = models.CharField(max_length=20, choices=JobType.choices, default=JobType.FULL_TIME)
    status = models.CharField(max_length=20, choices=Status.choices, default=Status.PENDING, db_index=True)

    is_remote = models.BooleanField(default=False)
    location = models.CharField(max_length=100, blank=True, help_text="e.g., Addis Ababa, or Remote")
    compensation_text = models.CharField(max_length=100, blank=True, help_text="e.g., 15,000 ETB, Equity, or Unpaid")

    # --- 4. AI & MATCHING PREPARATION ---
    # We store skills here so the V2 AI can do exact intersection math
    required_skills = models.ManyToManyField(Skill, blank=True, related_name='opportunities')

    # --- 5. ANALYTICS ---
    views_count = models.PositiveIntegerField(default=0)
    applications_count = models.PositiveIntegerField(default=0)

    class Meta:
        ordering = ['-created_at']

    def __str__(self) -> str:
        return f"[{self.status}] {self.title}"

    # --- DYNAMIC ATTRIBUTION HELPER ---
    @property
    def attribution_type(self):
        """Used by the Frontend to render the correct UI Badge"""
        if self.is_official_admin_post:
            return "ADMIN"
        elif self.company:
            return "COMPANY"
        else:
            return "USER"


class JobApplication(TimeStampedModel):
    """
    The Gravity Link. Created instantly when a user clicks 'Link Profile'.
    """

    class Status(models.TextChoices):
        LINKED = 'LINKED', _('⚡ Linked')
        VIEWED = 'VIEWED', _('👀 Viewed')
        SHORTLISTED = 'SHORTLISTED', _('⭐ Shortlisted')
        REJECTED = 'REJECTED', _('❌ Not a Fit')
        HIRED = 'HIRED', _('🎉 Selected')

    id = models.UUIDField(primary_key=True, default=uuid.uuid4, editable=False)
    job = models.ForeignKey(JobPost, on_delete=models.CASCADE, related_name='applications')
    applicant = models.ForeignKey(settings.AUTH_USER_MODEL, on_delete=models.CASCADE, related_name='my_applications')

    # Optional 280-char note they can add when applying
    cover_note = models.CharField(max_length=280, blank=True)

    status = models.CharField(max_length=20, choices=Status.choices, default=Status.LINKED, db_index=True)

    # AI Future-Proofing: This float will hold the math calculation (e.g. 85.5%) in V2
    match_score = models.FloatField(default=0.0, db_index=True)

    class Meta:
        unique_together = ('job', 'applicant')  # A user can only apply once per job
        ordering = ['-match_score', '-created_at']  # Best matches automatically sort to the top

    def __str__(self) -> str:
        return f"{self.applicant.full_name} -> {self.job.title}"