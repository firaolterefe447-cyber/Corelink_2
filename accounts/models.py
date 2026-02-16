import uuid
import logging
from typing import Final, Optional
from django.db import models, transaction
from django.contrib.auth.models import AbstractUser, BaseUserManager
from django.utils.translation import gettext_lazy as _
from django.core.validators import RegexValidator
from django.templatetags.static import static
from django.urls import reverse

# ==============================================================================
# EXTERNAL DEPENDENCIES
# ==============================================================================
from core.models import TimeStampedModel
# Services are imported to handle ID generation and media optimization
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

# --- DEFAULT IDENTITY ASSETS ---
# Configuration for role-based default imagery.
# NOTE: Ensure these files exist in 'static/img/defaults/covers/' with the correct extensions.
DEFAULT_COVERS = {
    'EXPERT': 'img/defaults/covers/expert_blueprint.png',
    'VISIONARY': 'img/defaults/covers/visionary_growth.png',  # Configured as .png
    'FOUNDER': 'img/defaults/covers/founder_enterprise.png',
    'ADMIN': 'img/defaults/covers/founder_enterprise.png',
}

DEFAULT_FALLBACK_COVER = 'img/defaults/covers/generic_fallback.jpg'
DEFAULT_FALLBACK_AVATAR = 'img/defaults/avatar_placeholder.webp'


# ==============================================================================
# USER MANAGER
# ==============================================================================

class CustomUserManager(BaseUserManager):
    """
    Custom user manager that utilizes phone numbers as the primary identifier
    for authentication instead of usernames.
    """

    def create_user(self, phone_number: str, password: str = None, **extra_fields):
        """
        Create and save a User with the given phone number and password.
        """
        if not phone_number:
            raise ValueError(_('The Phone Number must be provided for authentication.'))

        extra_fields.setdefault('is_active', True)
        # Normalize phone number (strip whitespace)
        phone_number = phone_number.strip()

        user = self.model(phone_number=phone_number, **extra_fields)
        user.set_password(password)
        user.save(using=self._db)
        return user

    def create_superuser(self, phone_number: str, password: str = None, **extra_fields):
        """
        Create and save a Superuser with the given phone number and password.
        """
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
    Primary user model for the CoreLink platform.

    Inherits from AbstractUser to maintain Django auth compatibility while
    enforcing phone-based authentication and UUID primary keys.
    """

    class Role(models.TextChoices):
        FOUNDER = 'FOUNDER', _('Founder')
        EXPERT = 'EXPERT', _('Expert')
        VISIONARY = 'VISIONARY', _('Visionary')
        ADMIN = 'ADMIN', _('Admin')

    # 1. Identity & Keys
    id = models.UUIDField(
        primary_key=True,
        default=uuid.uuid4,
        editable=False,
        help_text=_("Unique UUID for the user account.")
    )

    # 2. Authentication (Phone-Number Based)
    username = None  # Disabled to enforce phone_number usage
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

    # 3. Public Profile & Governance
    corelink_id = models.CharField(
        _('Public Badge'),
        max_length=20,
        unique=True,
        null=True,
        blank=True,
        db_index=True,
        help_text=_("Human-readable unique ID (e.g., VIS-2024-001).")
    )
    role = models.CharField(max_length=10, choices=Role.choices, default=Role.VISIONARY, db_index=True)
    full_name = models.CharField(_('Legal Name'), max_length=150)
    telegram_handle = models.CharField(_('Telegram Handle'), max_length=100, blank=True, null=True)
    current_location = models.CharField(_('Current Location'), max_length=100, blank=True, null=True)

    # 4. Media Assets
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

    # 5. Account Status
    is_verified = models.BooleanField(_('Verification Status'), default=False)
    is_active = models.BooleanField(_('Active Switch'), default=True)

    # Configuration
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
    def get_absolute_url(self):
        """
        Master URL generator for all roles.
        Checks for slugs in the associated profile before falling back to CoreLink ID.
        """
        slug = None

        # Check the specific profile based on user role
        if self.role == self.Role.VISIONARY and hasattr(self, 'visionary_profile'):
            slug = self.visionary_profile.slug
        elif self.role == self.Role.EXPERT and hasattr(self, 'expert_profile'):
            slug = self.expert_profile.slug
        elif self.role == self.Role.FOUNDER and hasattr(self, 'founder_profile'):
            slug = self.founder_profile.slug

        # If a slug exists, use it. Otherwise, use the corelink_id.
        if slug:
            return reverse('public_profile', kwargs={'identifier': slug})

        return reverse('public_profile', kwargs={'identifier': self.corelink_id})
    @property
    def get_avatar_url(self) -> str:
        """
        Retrieves the avatar URL. Returns a default static asset if no
        avatar is uploaded or if the file path is invalid.
        """
        try:
            if self.avatar and hasattr(self.avatar, 'url'):
                return self.avatar.url
        except Exception:
            # Fallback for file system errors
            pass
        return static(DEFAULT_FALLBACK_AVATAR)

    @property
    def get_cover_image_url(self) -> str:
        """
        Retrieves the cover image URL with role-based fallback logic.

        Logic:
        1. Checks for a custom uploaded image.
        2. If not found, determines the default image based on user Role.
        3. Returns the static path for that role.
        """
        # 1. Attempt to return custom upload
        try:
            if self.cover_image and hasattr(self.cover_image, 'url'):
                return self.cover_image.url
        except Exception:
            pass

        # 2. Fallback: Determine static default based on Role
        # Defaults to VISIONARY if role is undefined
        role_key = self.role if self.role else 'VISIONARY'
        relative_path = DEFAULT_COVERS.get(role_key, DEFAULT_FALLBACK_COVER)

        return static(relative_path)

    def save(self, *args, **kwargs):
        """
        Overridden save method to ensure CoreLink ID generation.
        """
        # Generate CoreLink ID if missing and role is assigned
        if not self.corelink_id and self.role:
            try:
                self.corelink_id = generate_corelink_id(self.role)
            except Exception as e:
                # Log error but do not block the save transaction
                logger.error(f"Failed to generate CoreLink ID for {self.phone_number}: {e}")

        super().save(*args, **kwargs)

class StaffUser(CustomUser):
    class Meta:
        proxy = True
        verbose_name = _("Admin Staff")
        verbose_name_plural = _("Admin Staff")

    objects = CustomUserManager() # Use your existing manager
# ==============================================================================
# 2. SOCIAL LINKS MODEL
# ==============================================================================

class UniversalSocialLink(TimeStampedModel):
    """
    Stores external social media links for a user profile.
    """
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
    Stores contact information types (e.g., Phone, Email, WhatsApp).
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
        Determines the appropriate UI icon based on the contact method type.
        Returns a valid icon slug (e.g., for Lucide or Feather icons).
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
    Manages atomic sequence generation for CoreLink IDs to prevent duplication.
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
    """
    Generates a secure, unique path for uploaded CVs:
    private/applications/<user_id>/<random>.ext
    """
    ext = filename.split('.')[-1]
    # Fallback to 'unassigned' if user is not yet committed (edge case)
    user_id = instance.user.id if instance.user else "unassigned"
    return f"private/applications/{user_id}/{uuid.uuid4().hex[:8]}.{ext}"


class ApplicationRequest(TimeStampedModel):
    """
    Manages user applications for specific roles (Expert, Visionary, Founder).
    Includes JSON storage for flexible form data submission.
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
    Records volunteer contributions from non-registered or public users.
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
# SIGNALS & ASYNC PROCESSING
# ==============================================================================
from django.db.models.signals import post_save
from django.dispatch import receiver


def _process_user_images(user_pk: uuid.UUID):
    """
    Internal utility to process and optimize user images.
    Intended to be run outside the main request/response cycle.
    """
    try:
        user = CustomUser.objects.get(pk=user_pk)

        # 1. Optimize Avatar
        if user.avatar and hasattr(user.avatar, 'file'):
            if not user.avatar.name.lower().endswith('.webp'):
                optimized = optimize_avatar(user.avatar)
                if optimized:
                    user.avatar.save(optimized.name, optimized, save=False)
                    # Update using queryset to prevent recursive signal triggering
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
    Signal receiver to trigger asynchronous image optimization via transaction.on_commit.
    Ensures data is committed to DB before file processing begins.
    """
    # Trigger only if media files exist
    if instance.avatar or instance.cover_image:
        transaction.on_commit(lambda: _process_user_images(instance.pk))

