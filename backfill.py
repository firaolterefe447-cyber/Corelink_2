import os
import django
from django.utils.text import slugify

# This script is designed to be run within the Django environment
from profiles.models import VisionaryProfile, ExpertProfile, FounderProfile


def run():
    profiles = [VisionaryProfile, ExpertProfile, FounderProfile]

    for model in profiles:
        print(f"Checking {model.__name__}...")
        # Get users where slug is empty or None
        items = model.objects.filter(slug__isnull=True) | model.objects.filter(slug="")

        for item in items:
            # Use the user's full name
            base_name = item.user.full_name or "user"
            new_slug = slugify(base_name)

            # UNIQUE CHECK: If name exists, add a number
            final_slug = new_slug
            counter = 1
            while model.objects.filter(slug=final_slug).exists():
                final_slug = f"{new_slug}-{counter}"
                counter += 1

            # Use .update() to be fast and avoid signal loops
            model.objects.filter(pk=item.pk).update(slug=final_slug)
            print(f"DONE: {item.user.corelink_id} -> {final_slug}")


if __name__ == "__main__":
    run()