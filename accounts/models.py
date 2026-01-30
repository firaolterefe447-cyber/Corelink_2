import uuid
from typing import Final
from django.db import models
from django.contrib.auth.models import AbstractUser, BaseUserManager
from django.utils.translation import gettext_lazy as _
from django.core.validators import RegexValidator

# ==============================================================================
# EXTERNAL DEPENDENCIES
# ==============================================================================
from core.models import TimeStampedModel
from .services import generate_corelink_id
from core.services import optimize_avatar ,optimize_cover_image # Strictly imported from core/services

# ==============================================================================
# CONSTANTS
# ==============================================================================
PHONE_REGEX: Final = r'^\+?1?\d{9,15}$'


# ==============================================================================
# USER MANAGER
# ==============================================================================

class CustomUserManager(BaseUserManager):
    """
    Sovereign Manager: Enforces Phone Number as the unique identifier.
    """

    def create_user(self, phone_number, password=None, **extra_fields):
        if not phone_number:
            raise ValueError(_('The Phone Number must be provided for authentication.'))

        extra_fields.setdefault('is_active', True)
        user = self.model(phone_number=phone_number, **extra_fields)
        user.set_password(password)
        user.save(using=self._db)
        return user

    def create_superuser(self, phone_number, password=None, **extra_fields):
        extra_fields.setdefault('is_staff', True)
        extra_fields.setdefault('is_superuser', True)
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
    username = None
    phone_number = models.CharField(
        _('phone number'),
        max_length=15,
        unique=True,
        db_index=True,
        validators=[RegexValidator(regex=PHONE_REGEX, message=_("Format: +251..."))]
    )

    # 3. Public ID & Governance
    corelink_id = models.CharField(_('Public Badge'), max_length=20, unique=True, null=True, blank=True)
    role = models.CharField(max_length=10, choices=Role.choices, default=Role.VISIONARY)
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

    # --- ADDED: Cover Image ---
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

    def __str__(self) -> str:
        return f"{self.full_name} ({self.corelink_id or self.phone_number})"

    # --- CRASH-PROOF ACCESSORS ---
    @property
    def get_avatar_url(self):
        """Safely retrieve avatar URL."""
        try:
            if self.avatar:
                return self.avatar.url
        except Exception:
            pass
        return "/static/img/default-avatar.webp"

    @property
    def get_cover_image_url(self):
        """Safely retrieve cover image URL."""
        try:
            if self.cover_image:
                return self.cover_image.url
        except Exception:
            pass
        # Ensure you have a default cover in your static files
        return "/static/img/default-cover.webp"

    def save(self, *args, **kwargs):
        """Sovereign Lifecycle: Generates CoreLink ID and optimizes images."""

        # 1. Generate ID if missing
        if not self.corelink_id and self.role:
            self.corelink_id = generate_corelink_id(self.role)

        # 2. Optimize Avatar (Standard Quality)
        if self.avatar and hasattr(self.avatar, 'file'):
            try:
                # Only optimize if it's not already a webp (avoids recursion)
                if not self.avatar.name.lower().endswith('.webp'):
                    optimized_avatar = optimize_avatar(self.avatar)
                    if optimized_avatar:
                        self.avatar.save(optimized_avatar.name, optimized_avatar, save=False)
            except Exception:
                pass  # Fail-silent

        # 3. Optimize Cover Image (High Resolution - 4K)
        if self.cover_image and hasattr(self.cover_image, 'file'):
            try:
                # Only optimize if it's not already a webp
                if not self.cover_image.name.lower().endswith('.webp'):
                    # Use the HIGH RES optimizer here
                    optimized_cover = optimize_cover_image(self.cover_image)
                    if optimized_cover:
                        self.cover_image.save(optimized_cover.name, optimized_cover, save=False)
            except Exception:
                pass  # Fail-silent

        super().save(*args, **kwargs)
# ==============================================================================
# SOCIAL LINKS MODEL
# ==============================================================================

class UniversalSocialLink(TimeStampedModel):
    id = models.UUIDField(primary_key=True, default=uuid.uuid4, editable=False)
    user = models.ForeignKey(
        CustomUser,
        on_delete=models.CASCADE,
        related_name='social_links'
    )
    platform_name = models.CharField(('Platform'), max_length=50)
    url = models.URLField(('URL Payload'), max_length=500)
    icon_slug = models.CharField(max_length=50, default="link")
    order = models.PositiveIntegerField(default=0)

    class Meta:
        ordering = ['order']
        verbose_name = _("Social Link")


# ==============================================================================
# CONTACT METHODS MODEL
# ==============================================================================

class UniversalContactMethod(TimeStampedModel):
    """
    Table 3: UniversalContactMethod
    A Directory of Reachability.
    Updated: Now allows free-text entry for the method name (e.g., "Signal", "Office Line").
    """

    id = models.UUIDField(primary_key=True, default=uuid.uuid4, editable=False)
    user = models.ForeignKey(
        CustomUser,
        on_delete=models.CASCADE,
        related_name='contact_methods'
    )

    # CHANGED: Removed 'choices'. It is now a free text input.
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

    # --- ADDED: Smart Icon Guesser ---
    # This allows your templates to still show nice icons even with custom text
    @property
    def icon_name(self):
        """Returns a Lucide icon name based on the text input."""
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

        # Default icon if no match found
        return 'contact'

# ==============================================================================
# ATOMIC ID SEQUENCE MODEL
# ==============================================================================

class IDSequence(models.Model):
    prefix = models.CharField(('Role Prefix'), max_length=10, primary_key=True)
    year = models.IntegerField(('Year Code'))
    last_number = models.IntegerField(_('Last Sequence Number'), default=0)

    class Meta:
        verbose_name = _("ID Sequence Counter")
        unique_together = ('prefix', 'year')

    def __str__(self) -> str:
        return f"{self.prefix}-{self.year}: {self.last_number}"


# ==============================================================================
# ONBOARDING SYSTEM
# ==============================================================================

def application_cv_path(instance, filename):
    # Saves CVs to a private folder: private/applications/user_id/filename
    ext = filename.split('.')[-1]
    return f"private/applications/{instance.user.id}/{uuid.uuid4().hex[:8]}.{ext}"


class ApplicationRequest(TimeStampedModel):
    """
    FOR MEMBERS (Expert, Visionary, Founder).
    Links to a CustomUser account.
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

    # 1. LINK TO USER (The Account)
    user = models.ForeignKey(CustomUser, on_delete=models.CASCADE, related_name='application_requests')

    # 2. ROLE & STATUS
    role_type = models.CharField(max_length=20, choices=RoleType.choices)
    status = models.CharField(max_length=20, choices=Status.choices, default=Status.PENDING)

    # 3. PHYSICAL FILES (Only for Expert CVs)
    # Text data goes in JSON, but Files must have their own field.
    cv_file = models.FileField(upload_to=application_cv_path, null=True, blank=True)

    # 4. THE "SMART CONTAINER" (Stores all specific text fields)
    # This automatically stores the fields you defined:
    # EXPERT: { "headline": "...", "skills": "...", "narrative": "..." }
    # VISIONARY: { "institution": "...", "vision_essay": "...", "journey_essay": "..." }
    # FOUNDER: { "company_name": "...", "industry": "...", "pitch": "..." }
    submission_data = models.JSONField(default=dict)

    admin_notes = models.TextField(blank=True)

    class Meta:
        verbose_name = "Member Application"
        ordering = ['-created_at']

    def __str__(self):
        return f"{self.role_type}: {self.user.full_name}"


class CommunityContributor(TimeStampedModel):
    """
    FOR VOLUNTEERS (The "Ultra-Minimalist" Form).
    Does NOT require a User Account.
    """
    id = models.UUIDField(primary_key=True, default=uuid.uuid4, editable=False)

    full_name = models.CharField(max_length=150)
    telegram_username = models.CharField(max_length=100)

    # "How do you want to help?"
    contribution_area = models.CharField(max_length=200, help_text="e.g. Tech Support, Events")

    # "Why CoreLink?"
    message = models.TextField(verbose_name="Why CoreLink?")

    is_contacted = models.BooleanField(default=False, help_text="Checked when Admin has replied on Telegram")

    class Meta:
        verbose_name = "Community Volunteer"
        ordering = ['-created_at']

    def __str__(self):
        return f"Volunteer: {self.full_name} ({self.contribution_area})"