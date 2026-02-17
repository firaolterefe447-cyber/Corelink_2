import os
import django
import uuid
from django.utils.text import slugify

# Set up Django environment
os.environ.setdefault('DJANGO_SETTINGS_MODULE', 'Core_Link.settings')  # Change 'corelink' to your project name
django.setup()

from accounts.models import CustomUser
from profiles.models import FounderProfile
from accounts.models import ApplicationRequest  # Change 'your_app' to the app containing ApplicationRequest


def repair_founder_data():
    print("--- Starting Data Recovery Operation ---")

    # 1. Get all Founder Applications
    apps = ApplicationRequest.objects.filter(role_type='FOUNDER')
    total = apps.count()
    repaired = 0

    for app in apps:
        data = app.submission_data
        user = app.user

        # 2. Find or Create the Profile
        profile, created = FounderProfile.objects.get_or_create(user=user)

        # 3. Extract the "True" data from JSON
        # We look for the OLD keys used in the broken version
        true_mission = data.get('reason_for_joining')
        true_industry = data.get('industry') or data.get('sector')
        true_role = data.get('founder_role') or data.get('company_role')
        company_name = data.get('company_name')
        office_location = data.get('company_location')

        # 4. Repair the fields
        if true_mission:
            profile.mission_stmt = true_mission
        if true_industry:
            profile.sector = true_industry
        if true_role:
            profile.job_title = true_role
        if company_name:
            profile.company_name = company_name
        if office_location:
            profile.location = office_location

        # 5. Fix the Slug (Critical for URLs)
        if not profile.slug and company_name:
            profile.slug = f"{slugify(company_name)}-{str(uuid.uuid4())[:8]}"

        profile.save()
        repaired += 1
        print(f"✅ Repaired: {user.full_name} | Company: {company_name}")

    print(f"--- Finished! {repaired}/{total} profiles fixed. ---")


if __name__ == "__main__":
    repair_founder_data()