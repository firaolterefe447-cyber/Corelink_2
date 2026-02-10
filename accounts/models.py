import uuid
import logging
from typing import Final, Optional
from django.db import models, transaction
from django.contrib.auth.models import AbstractUser, BaseUserManager
from django.utils.translation import gettext_lazy as _
from django.core.validators import RegexValidator
from django.templatetags.static import static  # REQUIRED for default image paths

# ==============================================================================
# EXTERNAL DEPENDENCIES
# ==============================================================================
from core.models import TimeStampedModel
# Ensure these services handle exceptions internally to prevent crashes
from .services import generate_corelink_id
from core.services import optimize_avatar, optimize_cover_image

# ==============================================================================
# LOGGING CONFIGURATION
# ==============================================================================
logger = logging.getLogger(__name__)

# ==============================================================================
# CONSTANTS & VALIDATORS
# ==============================================================================
PHONE_REGEX: Final = r'^\+?1?\d{9,15}$'
phone_validator = RegexValidator(
    regex=PHONE_REGEX,
    message=_("Phone number must be entered in the format: '+251911234567'. Up to 15 digits allowed.")
)

# --- DEFAULT IDENTITY CONFIGURATION ---
# These paths must exist in your 'static' folder.
DEFAULT_COVERS = {
    'EXPERT': 'img/defaults/covers/expert_blueprint.png',      # Changed to .png
    'VISIONARY': 'img/defaults/covers/visionary_growth.jpg',   # Kept as .jpg (matches your screen)
    'FOUNDER': 'img/defaults/covers/founder_enterprise.png',   # Changed to .png
    'ADMIN': 'img/defaults/covers/founder_enterprise.png',     # Changed to .png
}
DEFAULT_FALLBACK_COVER = 'img/defaults/covers/generic_fallback.jpg'
DEFAULT_FALLBACK_AVATAR = 'img/defaults/avatar_placeholder.webp'


# ==============================================================================
# USER MANAGER
# ==============================================================================

class CustomUserManager(BaseUserManager):
    """
    Sovereign Manager: Enforces Phone Number as the unique identifier.
    Optimized for lookup speed and transactional integrity.
    """

    def create_user(self, phone_number: str, password: str = None, **extra_fields):
        if not phone_number:
            raise ValueError(_('The Phone Number must be provided for authentication.'))

        extra_fields.setdefault('is_active', True)
        # Ensure phone number is normalized if necessary (e.g., strip spaces)
        phone_number = phone_number.strip()

        user = self.model(phone_number=phone_number, **extra_fields)
        user.set_password(password)
        user.save(using=self._db)
        return user

    def create_superuser(self, phone_number: str, password: str = None, **extra_fields):
        extra_fields.setdefault('is_staff', True)
        extra_fields.setdefault('is_superuser', True)
        extra_fields.setdefault('role', 'ADMIN')

        if extra_fields.get('is_staff') is not True:
            raise ValueError(_('Superuser must have is_staff=True.'))
        if extra_fields.get('is_superuser') is not True:
            raise ValueError(_('Superuser must have is_superuser=True.'))

        return self.create_user(phone_number, password, **extra_fields)


# ==============================================================================
# 1. CORE IDENTITY MODEL
# ==============================================================================

class CustomUser(AbstractUser, TimeStampedModel):
    """
    Table 1: CustomUser (The Genesis Block)
    The central human entity. Optimized for mobile-first authentication.
    """

    class Role(models.TextChoices):
        FOUNDER = 'FOUNDER', _('Founder')
        EXPERT = 'EXPERT', _('Expert')
        VISIONARY = 'VISIONARY', _('Visionary')
        ADMIN = 'ADMIN', _('Admin')

    # 1. Identity & Cryptography
    id = models.UUIDField(
        primary_key=True,
        default=uuid.uuid4,
        editable=False,
        help_text=_("The Cryptographic Soul.")
    )

    # 2. Authentication (Phone-First)
    username = None  # Disabled to force phone_number usage
    phone_number = models.CharField(
        _('Phone Number'),
        max_length=15,
        unique=True,
        db_index=True,
        validators=[phone_validator],
        error_messages={
            'unique': _("A user with this phone number already exists."),
        },
    )

    # 3. Public ID & Governance
    corelink_id = models.CharField(
        _('Public Badge'),
        max_length=20,
        unique=True,
        null=True,
        blank=True,
        db_index=True,
        help_text=_("Unique human-readable ID (e.g., VIS-2024-001)")
    )
    role = models.CharField(max_length=10, choices=Role.choices, default=Role.VISIONARY, db_index=True)
    full_name = models.CharField(_('Legal Name'), max_length=150)
    telegram_handle = models.CharField(_('Telegram Handle'), max_length=100, blank=True, null=True)
    current_location = models.CharField(_('Current Location'), max_length=100, blank=True, null=True)

    # 4. Media
    avatar = models.ImageField(
        _('Avatar'),
        upload_to='public/avatars/',
        null=True,
        blank=True
    )

    cover_image = models.ImageField(
        _('Cover Image'),
        upload_to='public/covers/',
        null=True,
        blank=True
    )

    # 5. Status
    is_verified = models.BooleanField(_('Verification Status'), default=False)
    is_active = models.BooleanField(_('Active Switch'), default=True)

    # Auth Config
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

    # --- CRASH-PROOF ACCESSORS ---
    @property
    def get_avatar_url(self) -> str:
        """Safely retrieve avatar URL with fallback."""
        try:
            if self.avatar and hasattr(self.avatar, 'url'):
                return self.avatar.url
        except Exception:
            pass
        return static(DEFAULT_FALLBACK_AVATAR)

    @property
    def get_cover_image_url(self) -> str:
        """
        Safely retrieve cover image URL with Role-Based Default Logic.
        1. If User uploaded a file -> Return that file.
        2. If No file -> Return default image based on User Role.
        """
        # 1. Check for custom upload
        try:
            if self.cover_image and hasattr(self.cover_image, 'url'):
                return self.cover_image.url
        except Exception:
            pass

        # 2. Logic: Return path based on Role
        # This allows users to keep default or change it, without database bloat.
        role_key = self.role if self.role else 'VISIONARY'
        relative_path = DEFAULT_COVERS.get(role_key, DEFAULT_FALLBACK_COVER)

        return static(relative_path)

    def save(self, *args, **kwargs):
        """
        Sovereign Lifecycle.
        NOTE: Heavy image optimization is offloaded to signals to prevent
        request timeouts on Hahu Cloud.
        """
        # 1. Generate CoreLink ID if missing (Fast operation)
        if not self.corelink_id and self.role:
            try:
                self.corelink_id = generate_corelink_id(self.role)
            except Exception as e:
                logger.error(f"Failed to generate CoreLink ID for {self.phone_number}: {e}")
                # We do not block saving; ID can be set later manually if generation fails

        super().save(*args, **kwargs)


# ==============================================================================
# 2. SOCIAL LINKS MODEL
# ==============================================================================

class UniversalSocialLink(TimeStampedModel):
    id = models.UUIDField(primary_key=True, default=uuid.uuid4, editable=False)
    user = models.ForeignKey(
        CustomUser,
        on_delete=models.CASCADE,
        related_name='social_links',
        db_index=True
    )
    platform_name = models.CharField(_('Platform'), max_length=50)
    url = models.URLField(_('URL Payload'), max_length=500)
    icon_slug = models.CharField(max_length=50, default="link")
    order = models.PositiveIntegerField(default=0)

    class Meta:
        ordering = ['order']
        verbose_name = _("Social Link")
        indexes = [
            models.Index(fields=['user', 'order']),
        ]


# ==============================================================================
# 3. CONTACT METHODS MODEL
# ==============================================================================

class UniversalContactMethod(TimeStampedModel):
    """
    Table 3: UniversalContactMethod
    A Directory of Reachability.
    """

    id = models.UUIDField(primary_key=True, default=uuid.uuid4, editable=False)
    user = models.ForeignKey(
        CustomUser,
        on_delete=models.CASCADE,
        related_name='contact_methods',
        db_index=True
    )

    type = models.CharField(
        _('Platform / Method'),
        max_length=50,
        help_text=_("e.g., WhatsApp, Office Phone, Personal Email, Discord")
    )

    value = models.CharField(_('Contact Value'), max_length=255)

    class Meta:
        verbose_name = _("Contact Method")
        ordering = ['-created_at']

    def __str__(self):
        return f"{self.type}: {self.value}"

    @property
    def icon_name(self) -> str:
        """
        Heuristic determination of icon based on user input.
        Returns a valid Lucide/Feather icon string.
        """
        t = self.type.lower()
        if 'mail' in t: return 'mail'
        if 'phone' in t or 'mobile' in t or 'call' in t: return 'phone'
        if 'telegram' in t: return 'send'
        if 'whatsapp' in t: return 'message-circle'
        if 'linkedin' in t: return 'linkedin'
        if 'twitter' in t or 'x' in t: return 'twitter'
        if 'github' in t: return 'github'
        if 'web' in t or 'site' in t or 'portfolio' in t: return 'globe'
        if 'location' in t or 'address' in t or 'office' in t: return 'map-pin'
        return 'contact'


# ==============================================================================
# 4. ATOMIC ID SEQUENCE MODEL
# ==============================================================================

class IDSequence(models.Model):
    """
    Sequence Generator for CoreLink IDs.
    WARNING: Use select_for_update() when incrementing to ensure atomic consistency.
    """
    prefix = models.CharField(_('Role Prefix'), max_length=10, primary_key=True)
    year = models.IntegerField(_('Year Code'))
    last_number = models.IntegerField(_('Last Sequence Number'), default=0)

    class Meta:
        verbose_name = _("ID Sequence Counter")
        unique_together = ('prefix', 'year')

    def __str__(self) -> str:
        return f"{self.prefix}-{self.year}: {self.last_number}"


# ==============================================================================
# 5. ONBOARDING SYSTEM
# ==============================================================================

def application_cv_path(instance, filename: str) -> str:
    """Generates path: private/applications/<user_id>/<random>.ext"""
    ext = filename.split('.')[-1]
    # Handle case where user might not be set (rare edge case)
    user_id = instance.user.id if instance.user else "unassigned"
    return f"private/applications/{user_id}/{uuid.uuid4().hex[:8]}.{ext}"


class ApplicationRequest(TimeStampedModel):
    """
    Table 5: Member Application.
    Links to a CustomUser account. Stores unstructured data in Postgres JSONB.
    """

    class RoleType(models.TextChoices):
        EXPERT = "EXPERT", _("Expert")
        VISIONARY = "VISIONARY", _("Visionary")
        FOUNDER = "FOUNDER", _("Founder")

    class Status(models.TextChoices):
        PENDING = "PENDING", _("🟡 Pending Review")
        APPROVED = "APPROVED", _("🟢 Approved")
        REJECTED = "REJECTED", _("🔴 Rejected")

    id = models.UUIDField(primary_key=True, default=uuid.uuid4, editable=False)

    user = models.ForeignKey(
        CustomUser,
        on_delete=models.CASCADE,
        related_name='application_requests'
    )

    role_type = models.CharField(max_length=20, choices=RoleType.choices, db_index=True)
    status = models.CharField(max_length=20, choices=Status.choices, default=Status.PENDING, db_index=True)

    cv_file = models.FileField(upload_to=application_cv_path, null=True, blank=True)

    # Postgres JSONField for flexible schema (Expert skills vs Visionary essays)
    submission_data = models.JSONField(default=dict, blank=True)

    admin_notes = models.TextField(blank=True)

    class Meta:
        verbose_name = "Member Application"
        ordering = ['-created_at']
        indexes = [
            models.Index(fields=['status', 'role_type']),
        ]

    def __str__(self):
        return f"{self.role_type}: {self.user.full_name}"


class CommunityContributor(TimeStampedModel):
    """
    Table 6: Volunteers (No Login Required).
    """
    id = models.UUIDField(primary_key=True, default=uuid.uuid4, editable=False)

    full_name = models.CharField(max_length=150)
    telegram_username = models.CharField(max_length=100)
    contribution_area = models.CharField(max_length=200, help_text="e.g. Tech Support, Events")
    message = models.TextField(verbose_name="Why CoreLink?")

    is_contacted = models.BooleanField(
        default=False,
        help_text="Checked when Admin has replied on Telegram",
        db_index=True
    )

    class Meta:
        verbose_name = "Community Volunteer"
        ordering = ['-created_at']

    def __str__(self):
        return f"Volunteer: {self.full_name}"


# ==============================================================================
# SIGNALS & OPTIMIZATION LOGIC
# ==============================================================================
from django.db.models.signals import post_save
from django.dispatch import receiver


def _process_user_images(user_pk: uuid.UUID):
    """
    Background logic to process images.
    In a high-scale setup, this content would be inside a Celery task.
    """
    try:
        user = CustomUser.objects.get(pk=user_pk)

        # 1. Optimize Avatar
        if user.avatar and hasattr(user.avatar, 'file'):
            if not user.avatar.name.lower().endswith('.webp'):
                optimized = optimize_avatar(user.avatar)
                if optimized:
                    user.avatar.save(optimized.name, optimized, save=False)
                    # Use update to avoid triggering infinite signals or overwriting other fields
                    CustomUser.objects.filter(pk=user_pk).update(avatar=user.avatar.name)

        # 2. Optimize Cover Image
        if user.cover_image and hasattr(user.cover_image, 'file'):
            if not user.cover_image.name.lower().endswith('.webp'):
                optimized = optimize_cover_image(user.cover_image)
                if optimized:
                    user.cover_image.save(optimized.name, optimized, save=False)
                    CustomUser.objects.filter(pk=user_pk).update(cover_image=user.cover_image.name)

    except CustomUser.DoesNotExist:
        logger.warning(f"User {user_pk} not found during image optimization.")
    except Exception as e:
        logger.error(f"Image optimization error for User {user_pk}: {e}")


@receiver(post_save, sender=CustomUser)
def trigger_image_optimization(sender, instance, created, **kwargs):
    """
    Robust Signal Handler.
    Uses transaction.on_commit to ensure the User exists in the DB
    before we start processing files.
    """
    # Only run if there is actually a file to optimize
    if instance.avatar or instance.cover_image:
        transaction.on_commit(lambda: _process_user_images(instance.pk))