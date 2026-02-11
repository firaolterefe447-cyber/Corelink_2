from django.db.models.signals import post_save
from django.dispatch import receiver
from django.utils.text import slugify
import uuid

# Import your models here
from .models import VisionaryProfile, ExpertProfile, FounderProfile


def generate_unique_slug(klass, field_name, full_name):
    origin_slug = slugify(full_name)
    unique_slug = origin_slug
    while klass.objects.filter(**{field_name: unique_slug}).exists():
        unique_slug = f"{origin_slug}-{uuid.uuid4().hex[:4]}"
    return unique_slug


@receiver(post_save, sender=VisionaryProfile)
@receiver(post_save, sender=ExpertProfile)
@receiver(post_save, sender=FounderProfile)
def manage_slug_generation(sender, instance, created, **kwargs):
    # If the profile was just created, or slug is missing
    if created or not instance.slug:
        # Generate slug based on the User's full_name
        new_slug = generate_unique_slug(sender, 'slug', instance.user.full_name)

        # We use .update() instead of .save() to avoid re-triggering this signal
        sender.objects.filter(pk=instance.pk).update(slug=new_slug)