import uuid
import logging
from django.db import models
from django.conf import settings
from django.utils.translation import gettext_lazy as _
from model_utils.models import TimeStampedModel

logger = logging.getLogger(__name__)


# ==============================================================================
# SECTION 1: BUSINESS & MARKETPLACE NEEDS
# ==============================================================================

class BusinessChallenge(TimeStampedModel):
    class Status(models.TextChoices):
        OPEN = 'OPEN', _('Open')
        SOLVED = 'SOLVED', _('Solved')

    id = models.UUIDField(primary_key=True, default=uuid.uuid4, editable=False)
    company = models.ForeignKey('profiles.FounderProfile', on_delete=models.CASCADE, related_name='challenges')
    title = models.CharField(_("Challenge Title"), max_length=200)
    description = models.TextField(_("Challenge Description"))
    status = models.CharField(max_length=10, choices=Status.choices, default=Status.OPEN, db_index=True)

    class Meta:
        verbose_name = _("Business Challenge")
        verbose_name_plural = _("Business Challenges")
        ordering = ['-created']

    def __str__(self):
        return f"{self.title} | {self.company.company_name}"


class CompanyNeed(TimeStampedModel):
    """
    [JOB/ROLE POSTING]
    """

    class Category(models.TextChoices):
        FULL_TIME = 'FULL_TIME', _('Full-Time Job')
        PART_TIME = 'PART_TIME', _('Part-Time Job')
        FREELANCE = 'FREELANCE', _('Freelance / Contract')
        INTERNSHIP = 'INTERNSHIP', _('Internship')
        CO_FOUNDER = 'CO_FOUNDER', _('Co-Founder Role')
        PROJECT = 'PROJECT', _('Short-term Project')

    class Arrangement(models.TextChoices):
        REMOTE = 'REMOTE', _('Remote')
        ONSITE = 'ONSITE', _('On-Site')
        HYBRID = 'HYBRID', _('Hybrid')

    id = models.UUIDField(primary_key=True, default=uuid.uuid4, editable=False)
    company = models.ForeignKey('profiles.FounderProfile', on_delete=models.CASCADE, related_name='needs')

    title = models.CharField(_("Position Title"), max_length=200)
    description = models.TextField(_("Role Description"))
    category = models.CharField(max_length=20, choices=Category.choices, db_index=True)

    # --- FIX: Store skills as text instead of M2M to avoid IntegrityError ---
    required_skills = models.CharField(
        _("Required Skills"),
        max_length=500,
        help_text=_("Comma separated list (e.g. Python, Marketing, Sales)"),
        blank=True
    )

    arrangement = models.CharField(max_length=20, choices=Arrangement.choices, default=Arrangement.REMOTE)
    location = models.CharField(max_length=100, blank=True, null=True)
    is_active = models.BooleanField(default=True, db_index=True)

    class Meta:
        verbose_name = _("Company Need")
        verbose_name_plural = _("Company Needs")
        ordering = ['-created']

    def __str__(self):
        return f"{self.title} | {self.company.company_name}"

    # Helper for the template to loop through skills
    @property
    def skill_list(self):
        if self.required_skills:
            return [s.strip() for s in self.required_skills.split(',')]
        return []


# ==============================================================================
# SECTION 2: TEAMS
# ==============================================================================

# workspace/models.py

from django.db import models
from django.conf import settings
from model_utils.models import TimeStampedModel
import uuid


# ==============================================================================
# SECTION 2: ROBUST TEAMS SYSTEM
# ==============================================================================

from django.db import models
from django.conf import settings
from model_utils.models import TimeStampedModel
import uuid


# ==============================================================================
# SECTION 2: ROBUST TEAMS SYSTEM
# ==============================================================================

class Team(TimeStampedModel):
    class TeamType(models.TextChoices):
        STARTUP = 'STARTUP', '🚀 Startup Venture'
        BUSINESS = 'BUSINESS', '💼 SME / Business'
        PROJECT = 'PROJECT', '🛠️ Specific Project'
        HACKATHON = 'HACK', '⚡ Hackathon Team'
        LEARNING = 'LEARNING', '📚 Learning Group'
        NON_PROFIT = 'NON_PROFIT', '🌍 Social Impact'

    class Status(models.TextChoices):
        PENDING = 'PENDING', '⏳ Pending Admin Review'
        APPROVED = 'APPROVED', '✅ Active (Public)'
        REJECTED = 'REJECTED', '❌ Rejected'
        ARCHIVED = 'ARCHIVED', '📦 Archived'

    id = models.UUIDField(primary_key=True, default=uuid.uuid4, editable=False)


    name = models.CharField("Team Name", max_length=150, unique=True)
    mission = models.TextField("Mission Statement", help_text="What is the specific goal? Be detailed.")

    # Renamed from 'type' to 'team_type' to avoid Python keyword conflicts
    team_type = models.CharField(max_length=20, choices=TeamType.choices, default=TeamType.PROJECT)

    # Capacity Planning
    # Change these two lines to allow NULL temporarily
    leader = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.CASCADE,
        related_name='led_teams',
        null=True,  # Add this
        blank=True  # Add this
    )

    roles_needed = models.TextField(
        "Roles Needed",
        null=True,  # Add this
        blank=True,  # Add this
        help_text="..."
    )

    # Community Link (Hidden until joined)
    telegram_link = models.URLField("Telegram Group Link", blank=True, null=True,
                                    help_text="Create a group and paste the link here. Only members will see this.")

    # Status Fields
    status = models.CharField(max_length=20, choices=Status.choices, default=Status.PENDING, db_index=True)

    # THE FIELD YOU REQUESTED: Controls if the "Join" button is visible
    is_recruiting = models.BooleanField("Accepting Members", default=True,
                                        help_text="Toggle this off when your team is full.")

    admin_feedback = models.TextField(blank=True, help_text="Reason for rejection or feedback.")

    class Meta:
        verbose_name = "Team"
        verbose_name_plural = "Teams"
        ordering = ['-created']

    def __str__(self):
        return f"{self.name} ({self.get_status_display()})"


class TeamMembership(TimeStampedModel):
    """
    Tracks who is officially IN the team.
    """

    class Role(models.TextChoices):
        LEADER = 'LEADER', '👑 Leader'
        MEMBER = 'MEMBER', '🛠️ Member'

    id = models.UUIDField(primary_key=True, default=uuid.uuid4, editable=False)
    team = models.ForeignKey(Team, on_delete=models.CASCADE, related_name='memberships')
    user = models.ForeignKey(settings.AUTH_USER_MODEL, on_delete=models.CASCADE, related_name='team_memberships')
    role = models.CharField(max_length=20, choices=Role.choices, default=Role.MEMBER)
    joined_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        unique_together = ('team', 'user')
        verbose_name = "Team Membership"


class JoinRequest(TimeStampedModel):
    """
    Tracks users asking to join a team.
    """

    class Status(models.TextChoices):
        PENDING = 'PENDING', '⏳ Pending Leader Review'
        APPROVED = 'APPROVED', '✅ Accepted'
        REJECTED = 'REJECTED', '❌ Declined'

    id = models.UUIDField(primary_key=True, default=uuid.uuid4, editable=False)
    team = models.ForeignKey(Team, on_delete=models.CASCADE, related_name='join_requests')
    applicant = models.ForeignKey(settings.AUTH_USER_MODEL, on_delete=models.CASCADE, related_name='team_applications')

    narrative = models.TextField("Why do you want to join?", help_text="Explain your skills and motivation.")
    status = models.CharField(max_length=20, choices=Status.choices, default=Status.PENDING)

    class Meta:
        unique_together = ('team', 'applicant')
        ordering = ['-created']
# ==============================================================================
# SECTION 3: MARKETPLACE SUPPLY
# ==============================================================================

class PreferenceApplication(TimeStampedModel):
    class SeekingType(models.TextChoices):
        JOB = 'JOB', _('Seeking Professional Job')
        INTERNSHIP = 'INTERNSHIP', _('Seeking Internship')
        BOTH = 'BOTH', _('Open to Either')

    class Status(models.TextChoices):
        SUBMITTED = 'SUBMITTED', _('Application Received')
        VETTING = 'VETTING', _('Admin Reviewing Talents')
        HUNTING = 'HUNTING', _('Proactively Finding Matches')
        PLACED = 'PLACED', _('Successfully Placed')
        ARCHIVED = 'ARCHIVED', _('Closed / Not Seeking')

    id = models.UUIDField(primary_key=True, default=uuid.uuid4, editable=False)
    user = models.ForeignKey(settings.AUTH_USER_MODEL, on_delete=models.CASCADE, related_name='placement_preferences')
    target_role_title = models.CharField(max_length=150)
    seeking = models.CharField(max_length=15, choices=SeekingType.choices, default=SeekingType.BOTH)
    preferred_location = models.CharField(max_length=255)
    available_from = models.DateField()
    ideal_company_desc = models.TextField()
    min_pay_expectation = models.CharField(max_length=100, blank=True)
    value_proposition = models.TextField()
    status = models.CharField(max_length=20, choices=Status.choices, default=Status.SUBMITTED)
    admin_match_notes = models.TextField(blank=True)

    class Meta:
        verbose_name = _("Preference Application")
        verbose_name_plural = _("Preference Applications")
        ordering = ['-created']

    def __str__(self):
        return f"{self.user} | Seeking: {self.target_role_title}"


class ConnectionRequest(TimeStampedModel):
    class Status(models.TextChoices):
        APPLIED = 'APPLIED', _('Applied (Pending)')
        REVIEWING = 'REVIEWING', _('Admin Reviewing')
        MATCHING = 'MATCHING', _('Finding Match')
        CONNECTED = 'CONNECTED', _('Introduction Made')
        REJECTED = 'REJECTED', _('Rejected')
        CLOSED = 'CLOSED', _('Closed')

    id = models.UUIDField(primary_key=True, default=uuid.uuid4, editable=False)
    user = models.ForeignKey(settings.AUTH_USER_MODEL, on_delete=models.CASCADE, related_name='connection_applications')
    title = models.CharField(max_length=150)
    description = models.TextField()
    target_people_description = models.TextField()
    status = models.CharField(max_length=20, choices=Status.choices, default=Status.APPLIED, db_index=True)
    admin_notes = models.TextField(blank=True)
    assigned_connection = models.ForeignKey(settings.AUTH_USER_MODEL, on_delete=models.SET_NULL, null=True, blank=True,
                                            related_name='assigned_introductions')

    class Meta:
        verbose_name = _("Connection Request")
        verbose_name_plural = _("Connection Requests")
        ordering = ['-created']

    def __str__(self):
        return f"{self.title} ({self.get_status_display()})"