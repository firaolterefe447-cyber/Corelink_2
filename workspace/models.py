from django.db import models
from django.conf import settings
from core.models import TimeStampedModel
import uuid

class TeamFormationRequest(TimeStampedModel):
    """
    Table 21: The Initialization Wizard.
    """
    id = models.UUIDField(primary_key=True, default=uuid.uuid4, editable=False)
    initiator = models.ForeignKey(settings.AUTH_USER_MODEL, on_delete=models.CASCADE)
    objective_narrative = models.TextField(help_text="The Mission Goal")
    composition_narrative = models.TextField(help_text="Who is needed?")
    ip_agreement_at = models.DateTimeField(null=True, blank=True)
    status = models.CharField(max_length=20, default='Pending')

class SupportRequest(TimeStampedModel):
    """
    Table 22: Mentorship/Family Request.
    """
    class Type(models.TextChoices):
        FAMILY = 'FAMILY', 'Family Group'
        MENTOR = 'MENTOR', '1-on-1 Mentor'

    id = models.UUIDField(primary_key=True, default=uuid.uuid4, editable=False)
    user = models.ForeignKey(settings.AUTH_USER_MODEL, on_delete=models.CASCADE)
    request_type = models.CharField(max_length=20, choices=Type.choices)
    personal_narrative = models.TextField()
    preference_narrative = models.TextField()
    agreement_at = models.DateTimeField(auto_now_add=True)
    status = models.CharField(max_length=20, default='Pending')