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
def manage_slug_generation(sender, instance, created, **kwargs):
    # If the profile was just created, or slug is missing
    if created or not instance.slug:

        # 1. Determine the source text based on the model class
        if sender == FounderProfile:
            # For Founder, use the Company Name
            source_text = instance.company_name
        else:
            # For Visionary and Expert, use the User's Full Name
            source_text = instance.user.full_name

        # 2. Generate slug based on the determined source
        if source_text:
            new_slug = generate_unique_slug(sender, 'slug', source_text)

            # 3. Update using .update() to avoid signal recursion
            sender.objects.filter(pk=instance.pk).update(slug=new_slug)