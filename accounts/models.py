"""
Technical Specification for Authentication & Account Models
Domain: Core Identity & Network
Description: Custom User architecture utilizing Phone-Number authentication, 
role-based URL routing, and universal contact matrices.
"""

import logging
import uuid
from typing import Any, Final, Optional

from django.conf import settings
from django.contrib.auth.models import AbstractUser, BaseUserManager
from django.core.validators import RegexValidator
from django.db import models, transaction
from django.db.models.signals import post_save
from django.dispatch import receiver
from django.templatetags.static import static
from django.urls import reverse
from django.utils.translation import gettext_lazy as _

# ==============================================================================
# EXTERNAL DEPENDENCIES
# ==============================================================================
from core.models import TimeStampedModel
from core.services import optimize_avatar, optimize_cover_image
from .services import generate_corelink_id

logger = logging.getLogger(__name__)

# ==============================================================================
# CONSTANTS & VALIDATORS
# ==============================================================================
PHONE_REGEX: Final[str] = r'^\+?1?\d{9,15}$'

phone_validator = RegexValidator(
    regex=PHONE_REGEX,
    message=_("Phone number must be entered in the format: '+251911234567'. Up to 15 digits allowed.")
)

# --- DEFAULT IDENTITY ASSETS ---
DEFAULT_COVERS: Final[dict] = {
    'EXPERT': 'img/defaults/covers/expert_blueprint.png',
    'VISIONARY': 'img/defaults/covers/visionary_growth.png',
    'FOUNDER': 'img/defaults/covers/founder_enterprise.png',
    'ADMIN': 'img/defaults/covers/founder_enterprise.png',
}

DEFAULT_FALLBACK_COVER: Final[str] = 'img/defaults/covers/generic_fallback.jpg'
DEFAULT_FALLBACK_AVATAR: Final[str] = 'img/defaults/avatar_placeholder.webp'


# ==============================================================================
# 1. USER MANAGER
# ==============================================================================

class CustomUserManager(BaseUserManager):
    """
    Custom user manager enforcing phone numbers as the primary identifier
    for authentication, bypassing Django's default username requirement.
    """

    def create_user(self, phone_number: str, password: Optional[str] = None, **extra_fields: Any) -> 'CustomUser':
        if not phone_number:
            raise ValueError(_('The Phone Number must be provided for authentication.'))

        extra_fields.setdefault('is_active', True)
        phone_number = phone_number.strip()

        user = self.model(phone_number=phone_number, **extra_fields)
        user.set_password(password)
        user.save(using=self._db)
        return user

    def create_superuser(self, phone_number: str, password: Optional[str] = None, **extra_fields: Any) -> 'CustomUser':
        extra_fields.setdefault('is_staff', True)
        extra_fields.setdefault('is_superuser', True)
        extra_fields.setdefault('role', 'ADMIN')

        if extra_fields.get('is_staff') is not True:
            raise ValueError(_('Superuser must have is_staff=True.'))
        if extra_fields.get('is_superuser') is not True:
            raise ValueError(_('Superuser must have is_superuser=True.'))

        return self.create_user(phone_number, password, **extra_fields)


# ==============================================================================
# 2. CORE IDENTITY MODEL
# ==============================================================================

class CustomUser(AbstractUser, TimeStampedModel):
    """Primary user model for the CoreLink platform."""

    class Role(models.TextChoices):
        FOUNDER = 'FOUNDER', _('Founder')
        EXPERT = 'EXPERT', _('Expert')
        VISIONARY = 'VISIONARY', _('Visionary')
        ADMIN = 'ADMIN', _('Admin')

    # --- Identity & Keys ---
    id = models.UUIDField(primary_key=True, default=uuid.uuid4, editable=False)
    username = None  # Explicitly disable username

    phone_number = models.CharField(
        _('Phone Number'),
        max_length=15,
        unique=True,
        db_index=True,
        validators=[phone_validator],
        error_messages={'unique': _("A user with this phone number already exists.")},
    )

    corelink_id = models.CharField(
        _('Public Badge'),
        max_length=20,
        unique=True,
        null=True, blank=True,
        db_index=True,
        help_text=_("Human-readable unique ID (e.g., VIS-2024-001).")
    )

    # --- Public Profile & Governance ---
    role = models.CharField(max_length=10, choices=Role.choices, default=Role.VISIONARY, db_index=True)
    full_name = models.CharField(_('Legal Name'), max_length=150)
    telegram_handle = models.CharField(_('Telegram Handle'), max_length=100, blank=True, null=True)
    current_location = models.CharField(_('Current Location'), max_length=100, blank=True, null=True)

    # --- Media Assets ---
    avatar = models.ImageField(_('Avatar'), upload_to='public/avatars/', null=True, blank=True)
    cover_image = models.ImageField(_('Cover Image'), upload_to='public/covers/', null=True, blank=True)

    # --- Account Status ---
    is_verified = models.BooleanField(_('Verification Status'), default=False)
    is_active = models.BooleanField(_('Active Switch'), default=True)
    is_public = models.BooleanField(
        _("Public Visibility"),
        default=True,
        help_text="If unchecked, you will vanish from the Network/Nexus, but can still apply to jobs."
    )
    is_nexus_visible = models.BooleanField(
        _("Visible in Public Feed"),
        default=True,
        help_text=_("Uncheck this box to BAN the user from the public Nexus feed.")
    )
    is_selected = models.BooleanField(
        _("Admin Selected"),
        default=False,
        db_index=True,
        help_text=_("Pin this user to the top of the Nexus Feed.")
    )
    # --- Configuration ---
    USERNAME_FIELD = 'phone_number'
    REQUIRED_FIELDS = ['full_name']
    objects = CustomUserManager()

    class Meta:
        verbose_name = _("Custom User")
        verbose_name_plural = _("Custom Users")
        db_table = 'corelink_identity_user'
        ordering = ['-created_at']

    def __str__(self) -> str:
        return f"{self.full_name} ({self.corelink_id or self.phone_number})"

    # --- DYNAMIC PROPERTY ACCESSORS ---
    def get_absolute_url(self) -> str:
        """
        Master URL generator. Safely attempts to resolve highly specific model 
        relationships (like Company memberships) before falling back to base identifiers.
        """
        slug = None

        try:
            if self.role == self.Role.VISIONARY and hasattr(self, 'visionary_profile'):
                slug = self.visionary_profile.slug
            elif self.role == self.Role.EXPERT and hasattr(self, 'expert_profile'):
                slug = self.expert_profile.slug
            elif self.role == self.Role.FOUNDER:
                # Prioritize independent Company Profile if they have an active membership
                membership = self.company_memberships.filter(is_active=True).first()
                if membership and membership.company.slug:
                    slug = membership.company.slug
                elif hasattr(self, 'founder_profile'):
                    slug = self.founder_profile.slug
        except Exception as e:
            logger.warning(f"Error resolving absolute URL for user {self.id}: {e}")

        # Final Fallback: Route via Slug if found, otherwise via CoreLink ID, otherwise ID.
        identifier = slug or self.corelink_id or str(self.id)
        return reverse('public_profile', kwargs={'identifier': identifier})

    @property
    def get_avatar_url(self) -> str:
        try:
            if self.avatar and hasattr(self.avatar, 'url'):
                return self.avatar.url
        except Exception:
            pass
        return static(DEFAULT_FALLBACK_AVATAR)

    @property
    def get_cover_image_url(self) -> str:
        try:
            if self.cover_image and hasattr(self.cover_image, 'url'):
                return self.cover_image.url
        except Exception:
            pass

        role_key = self.role if self.role else 'VISIONARY'
        return static(DEFAULT_COVERS.get(role_key, DEFAULT_FALLBACK_COVER))

    def save(self, *args: Any, **kwargs: Any) -> None:
        """Ensures CoreLink ID generation occurs automatically on user creation."""
        if not self.corelink_id and self.role:
            try:
                self.corelink_id = generate_corelink_id(self.role)
            except Exception as e:
                logger.error(f"Failed to generate CoreLink ID for {self.phone_number}: {e}")
        super().save(*args, **kwargs)


class StaffUser(CustomUser):
    class Meta:
        proxy = True
        verbose_name = _("Admin Staff")
        verbose_name_plural = _("Admin Staff")

    objects = CustomUserManager()


# ==============================================================================
# 3. UNIVERSAL NETWORK MODELS
# ==============================================================================

class UniversalSocialLink(TimeStampedModel):
    """Stores external social media footprint for users."""
    id = models.UUIDField(primary_key=True, default=uuid.uuid4, editable=False)
    user = models.ForeignKey(CustomUser, on_delete=models.CASCADE, related_name='social_links', db_index=True)
    platform_name = models.CharField(_('Platform'), max_length=50)
    url = models.URLField(_('URL Payload'), max_length=500)
    icon_slug = models.CharField(max_length=50, default="link")
    order = models.PositiveIntegerField(default=0)

    class Meta:
        ordering = ['order']
        verbose_name = _("Social Link")
        indexes = [models.Index(fields=['user', 'order'])]


class UniversalContactMethod(TimeStampedModel):
    """Stores direct communication channels (Phone, Email, WhatsApp)."""
    id = models.UUIDField(primary_key=True, default=uuid.uuid4, editable=False)
    user = models.ForeignKey(CustomUser, on_delete=models.CASCADE, related_name='contact_methods', db_index=True)
    type = models.CharField(_('Platform / Method'), max_length=50)
    value = models.CharField(_('Contact Value'), max_length=255)

    class Meta:
        verbose_name = _("Contact Method")
        ordering = ['-created_at']

    def __str__(self) -> str:
        return f"{self.type}: {self.value}"

    @property
    def icon_name(self) -> str:
        """Determines UI icon based on the contact method string."""
        t = self.type.lower()
        if 'mail' in t: return 'mail'
        if any(x in t for x in ['phone', 'mobile', 'call']): return 'phone'
        if 'telegram' in t: return 'send'
        if 'whatsapp' in t: return 'message-circle'
        if 'linkedin' in t: return 'linkedin'
        if any(x in t for x in ['twitter', 'x']): return 'twitter'
        if 'github' in t: return 'github'
        if any(x in t for x in ['web', 'site', 'portfolio']): return 'globe'
        if any(x in t for x in ['location', 'address', 'office']): return 'map-pin'
        return 'contact'


# ==============================================================================
# 4. UTILITY & ONBOARDING MODELS
# ==============================================================================

class IDSequence(models.Model):
    """Manages atomic sequence generation for CoreLink IDs."""
    prefix = models.CharField(_('Role Prefix'), max_length=10, primary_key=True)
    year = models.IntegerField(_('Year Code'))
    last_number = models.IntegerField(_('Last Sequence Number'), default=0)

    class Meta:
        verbose_name = _("ID Sequence Counter")
        unique_together = ('prefix', 'year')

    def __str__(self) -> str:
        return f"{self.prefix}-{self.year}: {self.last_number}"


def application_cv_path(instance: Any, filename: str) -> str:
    ext = filename.split('.')[-1]
    user_id = instance.user.id if instance.user else "unassigned"
    return f"private/applications/{user_id}/{uuid.uuid4().hex[:8]}.{ext}"


class ApplicationRequest(TimeStampedModel):
    """Manages role upgrade requests (Expert, Visionary, Founder)."""

    class RoleType(models.TextChoices):
        EXPERT = "EXPERT", _("Expert")
        VISIONARY = "VISIONARY", _("Visionary")
        FOUNDER = "FOUNDER", _("Founder")

    class Status(models.TextChoices):
        PENDING = "PENDING", _("🟡 Pending Review")
        APPROVED = "APPROVED", _("🟢 Approved")
        REJECTED = "REJECTED", _("🔴 Rejected")

    id = models.UUIDField(primary_key=True, default=uuid.uuid4, editable=False)
    user = models.ForeignKey(CustomUser, on_delete=models.CASCADE, related_name='application_requests')
    role_type = models.CharField(max_length=20, choices=RoleType.choices, db_index=True)
    status = models.CharField(max_length=20, choices=Status.choices, default=Status.PENDING, db_index=True)
    cv_file = models.FileField(upload_to=application_cv_path, null=True, blank=True)
    submission_data = models.JSONField(default=dict, blank=True)
    admin_notes = models.TextField(blank=True)

    class Meta:
        verbose_name = "Member Application"
        ordering = ['-created_at']
        indexes = [models.Index(fields=['status', 'role_type'])]

    def __str__(self) -> str:
        return f"{self.role_type}: {self.user.full_name}"


class CommunityContributor(TimeStampedModel):
    """Records public volunteer submissions."""
    id = models.UUIDField(primary_key=True, default=uuid.uuid4, editable=False)
    full_name = models.CharField(max_length=150)
    telegram_username = models.CharField(max_length=100)
    contribution_area = models.CharField(max_length=200)
    message = models.TextField(verbose_name="Why CoreLink?")
    is_contacted = models.BooleanField(default=False, db_index=True)

    class Meta:
        verbose_name = "Community Volunteer"
        ordering = ['-created_at']

    def __str__(self) -> str:
        return f"Volunteer: {self.full_name}"


# ==============================================================================
# 5. ASYNC SIGNAL HANDLERS
# ==============================================================================

def _process_user_images(user_pk: uuid.UUID) -> None:
    """Internal utility executing the heavy image optimization logic."""
    try:
        user = CustomUser.objects.get(pk=user_pk)

        if user.avatar and hasattr(user.avatar, 'file') and not user.avatar.name.lower().endswith('.webp'):
            optimized = optimize_avatar(user.avatar)
            if optimized:
                user.avatar.save(optimized.name, optimized, save=False)
                CustomUser.objects.filter(pk=user_pk).update(avatar=user.avatar.name)

        if user.cover_image and hasattr(user.cover_image, 'file') and not user.cover_image.name.lower().endswith(
                '.webp'):
            optimized = optimize_cover_image(user.cover_image)
            if optimized:
                user.cover_image.save(optimized.name, optimized, save=False)
                CustomUser.objects.filter(pk=user_pk).update(cover_image=user.cover_image.name)

    except CustomUser.DoesNotExist:
        logger.warning(f"Optimization failed: User {user_pk} not found.")
    except Exception as e:
        logger.error(f"Image optimization error for User {user_pk}: {e}")


@receiver(post_save, sender=CustomUser)
def trigger_image_optimization(sender: Any, instance: CustomUser, created: bool, **kwargs: Any) -> None:
    """Schedules media optimization post-DB commit to prevent file locking."""
    if instance.avatar or instance.cover_image:
        transaction.on_commit(lambda: _process_user_images(instance.pk))