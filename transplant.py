import os
import django

os.environ.setdefault('DJANGO_SETTINGS_MODULE', 'corelink.settings') # Change 'corelink' to your project name
django.setup()

from profiles.models import FounderProfile, Company, CompanyMember

def move_data():
    profiles = FounderProfile.objects.all()
    for p in profiles:
        if p.company_name:
            # 1. Create the separate Company
            company = Company.objects.create(
                name=p.company_name,
                sector=p.sector,
                location=p.location,
                mission_stmt=p.mission_stmt
            )
            # 2. Link the User to that Company as OWNER
            CompanyMember.objects.get_or_create(
                user=p.user,
                company=company,
                role='OWNER',
                is_active=True
            )
            print(f"✅ Moved {p.company_name} for user {p.user.full_name}")

if __name__ == "__main__":
    move_data()