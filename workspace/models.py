import uuid
from django.db import models
from django.conf import settings


class TeamFormationRequest(models.Model):
    """
    Table 21: Initialization Wizard for New Ventures.
    """
    id = models.UUIDField(primary_key=True, default=uuid.uuid4, editable=False)

    # CRITICAL: related_name='team_requests' allows user.team_requests.all()
    initiator = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.CASCADE,
        related_name='team_requests'
    )

    objective_narrative = models.TextField()
    composition_narrative = models.TextField()
    ip_agreement_at = models.DateTimeField(null=True, blank=True)
    status = models.CharField(max_length=20, default='Pending')
    created_at = models.DateTimeField(auto_now_add=True)

    def __str__(self):
        return f"Team Req: {self.id}"


class SupportRequest(models.Model):
    """
    Table 22: Mentorship/Family Request.
    """

    class Type(models.TextChoices):
        FAMILY = 'FAMILY', 'Family Unit'
        MENTOR = 'MENTOR', 'One-on-One Mentor'

    id = models.UUIDField(primary_key=True, default=uuid.uuid4, editable=False)

    # CRITICAL: related_name='support_requests' allows user.support_requests.all()
    user = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.CASCADE,
        related_name='support_requests'
    )

    request_type = models.CharField(max_length=20, choices=Type.choices)
    personal_narrative = models.TextField()
    preference_narrative = models.TextField()
    agreement_at = models.DateTimeField(null=True, blank=True)
    status = models.CharField(max_length=20, default='Pending')
    created_at = models.DateTimeField(auto_now_add=True)

    def __str__(self):
        return f"Support Req: {self.id}"
