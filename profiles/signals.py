from django.db.models.signals import post_save
from django.dispatch import receiver
from django.utils.text import slugify
import uuid

# Import your models here
from .models import VisionaryProfile, ExpertProfile, FounderProfile


def generate_unique_slug(klass, field_name, source_text):
    """
    Renamed 'full_name' argument to 'source_text' to reflect
    that it can be a company name or a person's name.
    """
    origin_slug = slugify(source_text)
    unique_slug = origin_slug

    # If slugify returns empty (e.g. source_text was special chars), use uuid
    if not unique_slug:
        unique_slug = uuid.uuid4().hex[:8]

    while klass.objects.filter(**{field_name: unique_slug}).exists():
        unique_slug = f"{origin_slug}-{uuid.uuid4().hex[:4]}"
    return unique_slug


@receiver(post_save, sender=VisionaryProfile)
@receiver(post_save, sender=ExpertProfile)
@receiver(post_save, sender=FounderProfile)
@receiver(post_save, sender=VisionaryProfile)
@receiver(post_save, sender=ExpertProfile)
@receiver(post_save, sender=FounderProfile)
def manage_slug_generation(sender, instance, created, **kwargs):
    # Check if slug needs to be generated
    if created or not instance.slug:

        # FIX: Every profile (Visionary, Expert, AND Founder)
        # should use the person's name for their PERSONAL profile URL.
        source_text = getattr(instance.user, 'full_name', None)

        if source_text:
            new_slug = generate_unique_slug(sender, 'slug', source_text)

            # Update database directly to avoid re-triggering this signal
            sender.objects.filter(pk=instance.pk).update(slug=new_slug)


# profiles/signals.py
from django.db.models.signals import post_save, post_delete
from django.dispatch import receiver
from django.db import transaction

from accounts.models import CustomUser, UniversalSocialLink, UniversalContactMethod
from .models import (
    VisionaryProfile, Project, Certification, GrowthLog, LearningTarget, VisionBlock,
    ExpertProfile, ExpertSkill, ExpertCredential, ExpertProject, ExpertExperience, ExpertThought,
    FounderProfile, Company, CompanyService, CompanyMilestone, CompanyNews, CompanySocialLink, CompanyContactMethod
)
from .automatic_rating import ProfileRatingEngine


def _trigger_oracle(user_id):
    """Fires the Oracle asynchronously after the DB transaction is committed."""
    if user_id:
        transaction.on_commit(lambda: ProfileRatingEngine.update_user_rating(user_id))


# ==========================================
# 1. WATCH CORE IDENTITY & ACCOUNTS
# ==========================================
@receiver([post_save, post_delete], sender=CustomUser)
@receiver([post_save, post_delete], sender=UniversalSocialLink)
@receiver([post_save, post_delete], sender=UniversalContactMethod)
def watch_account_matrix(sender, instance, **kwargs):
    user_id = instance.id if sender == CustomUser else instance.user_id
    _trigger_oracle(user_id)


@receiver(post_save, sender=VisionaryProfile)
@receiver(post_save, sender=ExpertProfile)
@receiver(post_save, sender=FounderProfile)
def watch_base_profiles(sender, instance, **kwargs):
    _trigger_oracle(instance.user_id)


# ==========================================
# 2. WATCH VISIONARY PIPELINE
# ==========================================
@receiver([post_save, post_delete], sender=Project)
@receiver([post_save, post_delete], sender=Certification)
@receiver([post_save, post_delete], sender=GrowthLog)
@receiver([post_save, post_delete], sender=LearningTarget)
@receiver([post_save, post_delete], sender=VisionBlock)
def watch_visionary_nodes(sender, instance, **kwargs):
    if hasattr(instance, 'profile'):
        _trigger_oracle(instance.profile.user_id)


# ==========================================
# 3. WATCH EXPERT PIPELINE
# ==========================================
@receiver([post_save, post_delete], sender=ExpertSkill)
@receiver([post_save, post_delete], sender=ExpertCredential)
@receiver([post_save, post_delete], sender=ExpertProject)
@receiver([post_save, post_delete], sender=ExpertExperience)
@receiver([post_save, post_delete], sender=ExpertThought)
def watch_expert_nodes(sender, instance, **kwargs):
    if hasattr(instance, 'profile'):
        _trigger_oracle(instance.profile.user_id)


# ==========================================
# 4. WATCH FOUNDER & COMPANY PIPELINE
# ==========================================
@receiver([post_save, post_delete], sender=Company)
@receiver([post_save, post_delete], sender=CompanyService)
@receiver([post_save, post_delete], sender=CompanyMilestone)
@receiver([post_save, post_delete], sender=CompanyNews)
@receiver([post_save, post_delete], sender=CompanySocialLink)
@receiver([post_save, post_delete], sender=CompanyContactMethod)
def watch_enterprise_nodes(sender, instance, **kwargs):
    # Locate the root Company
    if sender == Company:
        company = instance
    else:
        company = instance.company

    # If the company's data changes, recalculate all active Founders attached to it
    if company:
        for member in company.members.filter(is_active=True):
            _trigger_oracle(member.user_id)