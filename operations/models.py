from django.db import models
from django.conf import settings
from core.models import TimeStampedModel
import uuid

class AchievementClaim(TimeStampedModel):
    """
    Table 23: Proof of Merit.
    """
    id = models.UUIDField(primary_key=True, default=uuid.uuid4, editable=False)
    user = models.ForeignKey(settings.AUTH_USER_MODEL, on_delete=models.CASCADE)
    title = models.CharField(max_length=200)
    description = models.TextField()
    evidence_file = models.FileField(upload_to='private/claims/', null=True, blank=True)
    evidence_image = models.ImageField(upload_to='public/claims/', null=True, blank=True)
    evidence_link = models.URLField(blank=True)
    status = models.CharField(max_length=20, default='Pending')
    admin_feedback = models.TextField(blank=True)

class FamilyUnit(TimeStampedModel):
    """
    Table 24: Micro-Community Shell.
    """
    id = models.UUIDField(primary_key=True, default=uuid.uuid4, editable=False)
    name = models.CharField(max_length=50, unique=True)
    lead_mentor = models.ForeignKey(settings.AUTH_USER_MODEL, on_delete=models.SET_NULL, null=True, related_name='mentored_families')
    telegram_link = models.URLField(max_length=500)

class FamilyMembership(TimeStampedModel):
    """
    Table 25: User-Family Link.
    """
    id = models.UUIDField(primary_key=True, default=uuid.uuid4, editable=False)
    family = models.ForeignKey(FamilyUnit, on_delete=models.CASCADE)
    user = models.OneToOneField(settings.AUTH_USER_MODEL, on_delete=models.CASCADE)


class AuditLog(models.Model):
    """
    Table 28: Security Blackbox.
    Immutable ledger of all Admin actions. Only visible to Superusers.
    """
    id = models.UUIDField(primary_key=True, default=uuid.uuid4, editable=False)

    # If an Admin is fired (deleted), we keep their name in history (SET_NULL)
    admin = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.SET_NULL,
        null=True,
        related_name='audit_actions'
    )

    # The user who was affected (e.g., the person whose claim was approved)
    target_user = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.SET_NULL,
        null=True,
        blank=True,
        related_name='audit_records'
    )

    action = models.CharField(max_length=200)  # e.g., "APPROVED_CLAIM", "BANNED_USER"

    # Stores the "Before" and "After" data in JSON format
    details = models.JSONField(default=dict, blank=True)

    # vital for security tracking
    ip_address = models.GenericIPAddressField(null=True, blank=True)

    timestamp = models.DateTimeField(auto_now_add=True)

    class Meta:
        ordering = ['-timestamp']
        verbose_name = "⚠️ Security Blackbox"
        verbose_name_plural = "⚠️ Security Blackbox"

    def __str__(self):
        return f"{self.admin} -> {self.action}"