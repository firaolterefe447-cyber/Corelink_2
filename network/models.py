import uuid
from django.db import models
from django.conf import settings


class NetworkPost(models.Model):
    # THE NATURE OF THE INITIATIVE
    class ProjectType(models.TextChoices):
        STARTUP = 'STARTUP', 'Startup / Business'  # Long-term commercial intent
        SPECIFIC_PROJECT = 'SPECIFIC_PROJECT', 'Specific Project'  # Defined, milestone-based work

    # THE MATURITY OF THE WORK
    class Stage(models.TextChoices):
        IDEATION = 'IDEATION', 'Ideation & Discovery'
        PROTOTYPING = 'PROTOTYPING', 'Prototyping & Build'
        VALIDATION = 'VALIDATION', 'Market Validation'
        TRACTION = 'TRACTION', 'Early Traction'
        EXPANSION = 'EXPANSION', 'Scale & Expansion'

    # THE TYPE OF PARTNERSHIP REQUIRED
    class Need(models.TextChoices):
        COFOUNDER = 'COFOUNDER', 'Co-Founder'
        COLLABORATOR = 'COLLABORATOR', 'Project Collaborator'
        TEAM = 'TEAM', 'Team Member'
        ADVISOR = 'ADVISOR', 'Advisor / Mentor'
        FEEDBACK = 'FEEDBACK', 'Feedback & Testing'

    # --- SYSTEM IDENTITY ---
    id = models.UUIDField(primary_key=True, default=uuid.uuid4, editable=False)
    author = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.CASCADE,
        related_name='network_posts'
    )

    # --- PART 1: THE INITIATIVE (What I am doing) ---
    headline = models.CharField(
        max_length=1500,
        help_text="A concise, professional title for the work."
    )
    description = models.TextField(
        help_text="Detailed overview of the project objectives and roadmap."
    )
    project_type = models.CharField(
        max_length=20,
        choices=ProjectType.choices,
        default=ProjectType.STARTUP
    )
    project_stage = models.CharField(
        max_length=20,
        choices=Stage.choices,
        default=Stage.IDEATION
    )

    # --- PART 2: THE REQUIREMENT (What I am looking for) ---
    need_type = models.CharField(
        max_length=20,
        choices=Need.choices,
        default=Need.COLLABORATOR
    )
    looking_for = models.TextField(
        help_text="Specify the expertise, commitment, and background required."
    )

    # --- PART 3: STATUS & METADATA ---
    is_active = models.BooleanField(
        default=True,
        help_text="Visible in the feed while active."
    )
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        ordering = ['-created_at']
        indexes = [
            models.Index(fields=['project_type', 'need_type', 'project_stage', 'is_active']),
        ]

    def __str__(self):
        return f"[{self.get_project_type_display()}] {self.headline}"