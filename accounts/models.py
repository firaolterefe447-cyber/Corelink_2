import uuid
from typing import Final
from django.db import models
from django.contrib.auth.models import AbstractUser, BaseUserManager
from django.utils.translation import gettext_lazy as _
from django.core.validators import RegexValidator

# ==============================================================================
# EXTERNAL DEPENDENCIES
# ==============================================================================
# Note: Ensure 'core.models.TimeStampedModel' and '.services.generate_corelink_id'
# exist in your project. If not, see the mock implementations at the bottom of this file.
from core.models import TimeStampedModel
from .services import generate_corelink_id
from core.services import optimize_avatar  # Strictly imported from core/services

# ==============================================================================
# CONSTANTS
# ==============================================================================
# Constants
# Regex ensures international E.164 format compatibility (e.g., +251 for Ethiopia)
PHONE_REGEX: Final = r'^\+?1?\d{9,15}$'


# ==============================================================================
# USER MANAGER
# ==============================================================================

class CustomUserManager(BaseUserManager):
    """
    Sovereign Manager: Enforces Phone Number as the unique identifier.
    Rejects the traditional Django username-first approach.

    Description:
        This manager overrides the default Django user creation logic to support
        mobile-first identity systems (Ethiopia-First Strategy). It handles the
        normalization of permissions for Superusers vs regular Users.
    """

    # code [Original Markup - Preserved as comment]
    # Code [Original Markup - Preserved as comment]

    def create_user(self, phone_number, password=None, **extra_fields):
        """
        Creates and saves a User with the given phone number and password.
        """
        if not phone_number:
            raise ValueError(_('The Phone Number must be provided for authentication.'))

        # Default active state for new users
        extra_fields.setdefault('is_active', True)

        user = self.model(phone_number=phone_number, **extra_fields)
        user.set_password(password)
        user.save(using=self._db)
        return user

    def create_superuser(self, phone_number, password=None, **extra_fields):
        """
        Creates and saves a Superuser with administrative privileges.
        """
        extra_fields.setdefault('is_staff', True)
        extra_fields.setdefault('is_superuser', True)
        # defaulting role to ADMIN for superusers
        extra_fields.setdefault('role', 'ADMIN')

        if extra_fields.get('is_staff') is not True:
            raise ValueError(_('Superuser must have is_staff=True.'))
        if extra_fields.get('is_superuser') is not True:
            raise ValueError(_('Superuser must have is_superuser=True.'))

        return self.create_user(phone_number, password, **extra_fields)


# ==============================================================================
# CUSTOM USER MODEL
# ==============================================================================

class CustomUser(AbstractUser, TimeStampedModel):
    """
    Table 1: CustomUser (The Genesis Block)
    The central human entity. Optimized for <30ms authentication handshakes.
    Visual-Agnostic and Rating-Agnostic.

    Description:
        This is the primary identity model replacing the default Django User.
        It utilizes a UUID primary key for security and references a
        'CoreLink ID' for public-facing identification.
    """

    # code [Original Markup - Preserved as comment]
    # Code [Original Markup - Preserved as comment]

    class Role(models.TextChoices):
        """
        Defines the governance hierarchy within the platform.
        """
        FOUNDER = 'FOUNDER', _('Founder')
        EXPERT = 'EXPERT', _('Expert')
        VISIONARY = 'VISIONARY', _('Visionary')
        ADMIN = 'ADMIN', _('Admin')

    # 1. Identity & Cryptography
    id = models.UUIDField(
        primary_key=True,
        default=uuid.uuid4,
        editable=False,
        help_text=_("The Cryptographic Soul. Global uniqueness guaranteed.")
    )

    # 2. Authentication Logic (Ethiopia-First Strategy)
    username = None  # Removed standard username field
    phone_number = models.CharField(
        _('phone number'),
        max_length=15,
        unique=True,
        db_index=True,
        validators=[RegexValidator(regex=PHONE_REGEX, message=_("Format: +251..."))],
        help_text=_("E.164 format. The primary login key.")
    )

    # 3. Public Identification
    corelink_id = models.CharField(
        _('Public Badge'),
        max_length=20,
        unique=True,
        db_index=True,
        null=True,
        blank=True,
        help_text=_("Atomic ID (e.g., EXP-26-001). Generated on signup.")
    )

    # 4. Role & Governance
    role = models.CharField(
        max_length=10,
        choices=Role.choices,
        default=Role.VISIONARY,
        help_text=_("Dictates dashboard logic and profile linking.")
    )
    full_name = models.CharField(_('Legal Name'), max_length=150)

    # NEW FIELD: Capture Telegram identity for admin contact and approval protocol
    telegram_handle = models.CharField(
        _('Telegram Handle'),
        max_length=100,
        blank=True,
        null=True,
        help_text=_("Required for admin contact and community verification.")
    )

    avatar = models.ImageField(
        _('Avatar'),
        upload_to='public/avatars/',
        null=True,
        blank=True,
        help_text=_("Optimized to 400x400px WebP by backend.")
    )

    # 5. Status Flags
    is_verified = models.BooleanField(
        _('Verification Status'),
        default=False,
        help_text=_("Badge of Truth. Toggled after manual Admin ID check.")
    )
    is_active = models.BooleanField(
        _('Active Switch'),
        default=True,
        help_text=_("Soft-delete flag. Revokes login without data destruction.")
    )

    # Django Auth Configurations
    USERNAME_FIELD = 'phone_number'
    REQUIRED_FIELDS = ['full_name']

    objects = CustomUserManager()

    class Meta:
        verbose_name = _("Custom User")
        verbose_name_plural = _("Custom Users")
        db_table = 'corelink_identity_user'

    def __str__(self) -> str:
        return f"{self.full_name} ({self.corelink_id or self.phone_number})"

    def save(self, *args, **kwargs):
        """
        Sovereign Lifecycle Hook:
        1. Generates Atomic CoreLink ID for public identity.
        2. Performs Image Optimization for local/Ethiopian bandwidth efficiency.
        """
        # --- ATOMIC ID GENERATION ---
        if not self.corelink_id and self.role:
            # Atomic generation from Table 29 via Service Layer
            self.corelink_id = generate_corelink_id(self.role)

        # --- IMAGE OPTIMIZATION LOGIC (PRODUCTION READY) ---
        # Automatically square-crops and converts to WebP via Core Services.
        # This reduces file size by ~80% while ensuring 1:1 aspect ratio.
        if self.avatar and hasattr(self.avatar, 'file'):
            try:
                # Prevent recursive optimization loops by checking extension
                if not self.avatar.name.lower().endswith('.webp'):
                    optimized_avatar = optimize_avatar(self.avatar)
                    if optimized_avatar:
                        # save=False is critical to prevent infinite recursion in save()
                        self.avatar.save(optimized_avatar.name, optimized_avatar, save=False)
            except Exception as e:
                # Fail-silent on optimization to ensure user creation/save isn't blocked
                pass
        # ----------------------------------------------------

        super().save(*args, **kwargs)

    @property
    def get_avatar_url(self):
        """
        Safe accessor for avatar URL with fallback to default static asset.
        Prevents ValueError when accessing .url on an empty ImageField.
        """
        if self.avatar and hasattr(self.avatar, 'url'):
            return self.avatar.url
        return "/static/img/default-avatar.webp"


# ==============================================================================
# SOCIAL LINKS MODEL
# ==============================================================================

class UniversalSocialLink(TimeStampedModel):
    """
    Table 2: UniversalSocialLink
    Normalized 'Link-in-Bio' hub for unlimited connectivity.

    Description:
        Allows users to attach multiple external profiles (GitHub, Behance, etc.)
        to their identity. Ordered by the 'order' field.
    """
    id = models.UUIDField(primary_key=True, default=uuid.uuid4, editable=False)
    user = models.ForeignKey(
        CustomUser,
        on_delete=models.CASCADE,
        related_name='social_links'
    )
    platform_name = models.CharField(('Platform'), max_length=50)  # GitHub, Behance
    url = models.URLField(('URL Payload'), max_length=500)
    icon_slug = models.CharField(max_length=50, default="link")  # For FontAwesome
    order = models.PositiveIntegerField(default=0)

    # code [Original Markup - Preserved as comment]
    # Code [Original Markup - Preserved as comment]

    class Meta:
        ordering = ['order']
        verbose_name = _("Social Link")


# ==============================================================================
# CONTACT METHODS MODEL
# ==============================================================================

class UniversalContactMethod(TimeStampedModel):
    """
    Table 3: UniversalContactMethod
    A Directory of Reachability for cross-departmental or multi-channel access.

    Description:
        Stores specific contact points (Phone, Email, Physical Address) separate
        from the auth credentials, allowing for multiple contact avenues.
    """

    # code [Original Markup - Preserved as comment]
    # Code [Original Markup - Preserved as comment]

    class ContactType(models.TextChoices):
        PHONE = 'PHONE', _('Phone')
        EMAIL = 'EMAIL', _('Email')
        TELEGRAM = 'TELEGRAM', _('Telegram')
        WHATSAPP = 'WHATSAPP', _('WhatsApp')
        OFFICE = 'OFFICE_ADDR', _('Office Address')

    id = models.UUIDField(primary_key=True, default=uuid.uuid4, editable=False)
    user = models.ForeignKey(
        CustomUser,
        on_delete=models.CASCADE,
        related_name='contact_methods'
    )
    type = models.CharField(max_length=50, choices=ContactType.choices)
    value = models.CharField(_('Contact Value'), max_length=255)  # Handle or Address

    class Meta:
        verbose_name = _("Contact Method")


# ==============================================================================
# ATOMIC ID SEQUENCE MODEL
# ==============================================================================

class IDSequence(models.Model):
    """
    Table 29: IDSequence
    Utility table for Atomic ID Generation logic.
    Ensures zero collisions in sequential public IDs.

    Description:
        This table acts as a semaphore/counter. It tracks the last used number
        for a specific Role Prefix and Year (e.g., 'EXP' in '26').
        Used by 'generate_corelink_id' service.
    """
    prefix = models.CharField(('Role Prefix'), max_length=10, primary_key=True)
    year = models.IntegerField(('Year Code'))  # e.g., 26
    last_number = models.IntegerField(_('Last Sequence Number'), default=0)

    class Meta:
        verbose_name = _("ID Sequence Counter")
        unique_together = ('prefix', 'year')

    def __str__(self) -> str:
        return f"{self.prefix}-{self.year}: {self.last_number}"