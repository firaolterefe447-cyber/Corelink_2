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