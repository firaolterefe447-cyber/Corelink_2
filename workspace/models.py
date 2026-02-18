import uuid
import logging
from django.db import models
from django.conf import settings
from django.utils.translation import gettext_lazy as _
from model_utils.models import TimeStampedModel

logger = logging.getLogger(__name__)


# ==============================================================================
# SECTION 1: BUSINESS & MARKETPLACE NEEDS
# Models representing problems to solve or roles to fill.
# ==============================================================================

class BusinessChallenge(TimeStampedModel):
    """
    [DEMAND SIGNAL]
    Represents a specific hurdle a company is facing.
    Used to attract advisors, mentors, or specific talent solutions.
    """

    class Status(models.TextChoices):
        OPEN = 'OPEN', _('Open')
        SOLVED = 'SOLVED', _('Solved')

    id = models.UUIDField(primary_key=True, default=uuid.uuid4, editable=False)

    company = models.ForeignKey(
        'profiles.FounderProfile',
        on_delete=models.CASCADE,
        related_name='challenges'
    )

    title = models.CharField(
        _("Challenge Title"),
        max_length=200,
        help_text=_("Keep it concise, e.g., 'Payment Gateway Integration Blocked'")
    )

    description = models.TextField(
        _("Challenge Description"),
        help_text=_("Describe the issue, current setup, and desired outcome.")
    )

    status = models.CharField(
        max_length=10,
        choices=Status.choices,
        default=Status.OPEN,
        db_index=True
    )

    class Meta:
        verbose_name = _("Business Challenge")
        verbose_name_plural = _("Business Challenges")
        # Fixed: TimeStampedModel uses 'created', not 'created_at'
        ordering = ['-created']

    def __str__(self):
        return f"{self.title} | {self.company.company_name}"


class CompanyNeed(TimeStampedModel):
    """
    [JOB/ROLE POSTING]
    Represents a vacancy or specific resource requirement for a company.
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

    company = models.ForeignKey(
        'profiles.FounderProfile',
        on_delete=models.CASCADE,
        related_name='needs'
    )

    # Core Info
    title = models.CharField(_("Position Title"), max_length=200)
    description = models.TextField(_("Role Description"))

    category = models.CharField(
        max_length=20,
        choices=Category.choices,
        db_index=True
    )

    # Skills - ManyToMany relation to a Skill model
    required_skills = models.ManyToManyField(
        'profiles.ExpertSkill',
        related_name='needs',
        blank=True
    )

    # Logistics
    arrangement = models.CharField(
        max_length=20,
        choices=Arrangement.choices,
        default=Arrangement.REMOTE
    )

    location = models.CharField(
        max_length=100,
        blank=True,
        null=True,
        help_text=_("City/Country")
    )

    is_active = models.BooleanField(default=True, db_index=True)

    class Meta:
        verbose_name = _("Company Need")
        verbose_name_plural = _("Company Needs")
        # Fixed: TimeStampedModel uses 'created', not 'created_at'
        ordering = ['-created']

    def __str__(self):
        return f"{self.title} | {self.company.company_name}"


# ==============================================================================
# SECTION 2: COLLABORATION (TEAMS)
# Models for grouping users together (Startups, Hackathons, Projects).
# ==============================================================================

class Team(TimeStampedModel):
    """
    [COLLABORATION UNIT]
    A Team is a container for users working together.
    Different from a 'FounderProfile' (Business Entity), this is the working group.
    """

    class TeamType(models.TextChoices):
        # Business
        STARTUP = 'STARTUP', _('Startup Venture')
        BUSINESS = 'BUSINESS', _('SME / Agency')
        # Project based
        PROJECT = 'PROJECT', _('Specific Project')
        PARTNERSHIP = 'PARTNERSHIP', _('Business Partnership')
        RESEARCH = 'RESEARCH', _('Research & Development')
        # Community
        HACKATHON = 'HACK', _('Hackathon Team')
        COMMUNITY = 'COMMUNITY', _('Learning Group')
        NON_PROFIT = 'NON_PROFIT', _('Social Impact / NGO')

    id = models.UUIDField(primary_key=True, default=uuid.uuid4, editable=False)

    creator = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.CASCADE,
        related_name='created_teams'
    )

    name = models.CharField(max_length=150, unique=True)
    mission = models.TextField(help_text=_("What are you building together?"))

    type = models.CharField(
        max_length=20,
        choices=TeamType.choices,
        default=TeamType.PROJECT
    )

    is_recruiting = models.BooleanField(
        default=True,
        help_text=_("If checked, this team appears in 'Join a Team' search results.")
    )

    class Meta:
        verbose_name = _("Team")
        verbose_name_plural = _("Teams")
        ordering = ['name']

    def __str__(self):
        return self.name


class TeamMembership(TimeStampedModel):
    """
    [RELATIONSHIP TABLE]
    Assigns a CustomUser to a Team with a specific role and permissions category.
    """

    class RoleCategory(models.TextChoices):
        FOUNDER = 'FOUNDER', _('Founder/Lead')
        MEMBER = 'MEMBER', _('Member/Builder')
        ADVISOR = 'ADVISOR', _('Advisor/Mentor')

    id = models.UUIDField(primary_key=True, default=uuid.uuid4, editable=False)

    team = models.ForeignKey(
        Team,
        on_delete=models.CASCADE,
        related_name='members'
    )

    user = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.CASCADE,
        related_name='team_memberships'
    )

    # Flexible title (e.g., "Lead Backend Dev" or "Chief of Staff")
    role = models.CharField(
        max_length=50,
        help_text=_("Type your role (e.g., Student, Mentor, Co-Founder)")
    )

    # Standardized Category for permissions logic
    category = models.CharField(
        max_length=20,
        choices=RoleCategory.choices,
        default=RoleCategory.MEMBER
    )

    class Meta:
        unique_together = ('team', 'user')
        verbose_name = _("Team Member")
        verbose_name_plural = _("Team Members")

    def __str__(self):
        return f"{self.user} in {self.team.name}"


# ==============================================================================
# SECTION 3: MARKETPLACE SUPPLY (THE TALENT)
# Unified availability signal for Experts and Visionaries.
# ==============================================================================

class PreferenceApplication(TimeStampedModel):
    """
    [TALENT WAITLIST]
    A proactive application where users define their 'Ideal Placement'.
    Admins use these preferences to hunt for matching Jobs or Internships.
    """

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

    # The Talent (Expert, Visionary, or Student)
    user = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.CASCADE,
        related_name='placement_preferences'
    )

    # The Preference Form
    target_role_title = models.CharField(
        max_length=150,
        help_text=_("e.g. 'Senior Marketing Lead' or 'Graduate Software Intern'")
    )

    seeking = models.CharField(
        max_length=15,
        choices=SeekingType.choices,
        default=SeekingType.BOTH
    )

    # Location & Availability
    preferred_location = models.CharField(
        max_length=255,
        help_text=_("e.g. 'Addis Ababa only' or 'Remote (Global)'")
    )

    available_from = models.DateField(
        help_text=_("When can you start if we find a match?")
    )

    # Success Criteria
    ideal_company_desc = models.TextField(
        help_text=_("Describe the type of culture or industry you want.")
    )

    min_pay_expectation = models.CharField(
        max_length=100,
        blank=True,
        help_text=_("Monthly ETB or 'Unpaid' (for internships).")
    )

    # The "Pitch"
    value_proposition = models.TextField(
        help_text=_("In 3 sentences, why should a company hire you for this role?")
    )

    # Admin Matchmaking Logic
    status = models.CharField(
        max_length=20,
        choices=Status.choices,
        default=Status.SUBMITTED
    )

    admin_match_notes = models.TextField(
        blank=True,
        help_text=_("Internal: List of companies/visionaries we should pitch this user to.")
    )

    class Meta:
        verbose_name = _("Preference Application")
        verbose_name_plural = _("Preference Applications")
        # Fixed: TimeStampedModel uses 'created', not 'created_at'
        ordering = ['-created']

    def __str__(self):
        return f"{self.user} | Seeking: {self.target_role_title}"


# ==============================================================================
# SECTION 4: NETWORKING (VETTED CONNECTIONS)
# Controlled introductions between users.
# ==============================================================================

class ConnectionRequest(TimeStampedModel):
    """
    [CONCIERGE NETWORKING]
    A universal application to be connected with specific people.
    workflow: User applies -> Admin Reviews -> Admin Assigns 'assigned_connection'
    """

    class Status(models.TextChoices):
        APPLIED = 'APPLIED', _('Applied (Pending Admin Review)')
        REVIEWING = 'REVIEWING', _('Admin Reviewing')
        MATCHING = 'MATCHING', _('Finding Right Match')
        CONNECTED = 'CONNECTED', _('Introduction Made')
        REJECTED = 'REJECTED', _('Rejected')
        CLOSED = 'CLOSED', _('Closed')

    id = models.UUIDField(primary_key=True, default=uuid.uuid4, editable=False)

    user = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.CASCADE,
        related_name='connection_applications'
    )

    # Request Details
    title = models.CharField(
        max_length=150,
        help_text=_("A short, clear headline for your request.")
    )

    description = models.TextField(
        help_text=_("Describe your current project, goal, or situation.")
    )

    target_people_description = models.TextField(
        help_text=_("Describe the specific type of person you want to meet.")
    )

    # Administration
    status = models.CharField(
        max_length=20,
        choices=Status.choices,
        default=Status.APPLIED,
        db_index=True
    )

    admin_notes = models.TextField(
        blank=True,
        help_text=_("Internal notes: Why was this accepted/rejected?")
    )

    # The Match (Result)
    assigned_connection = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.SET_NULL,
        null=True,
        blank=True,
        related_name='assigned_introductions',
        help_text=_("The person the Admin team has matched with this request.")
    )

    class Meta:
        verbose_name = _("Connection Request")
        verbose_name_plural = _("Connection Requests")
        # Fixed: TimeStampedModel uses 'created', not 'created_at'
        ordering = ['-created']

    def __str__(self):
        return f"{self.title} ({self.get_status_display()})"