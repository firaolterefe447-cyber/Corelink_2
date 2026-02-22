from django.db import migrations
from django.utils.text import slugify


def migrate_company_data(apps, schema_editor):
    FounderProfile = apps.get_model('profiles', 'FounderProfile')
    Company = apps.get_model('profiles', 'Company')
    CompanyMember = apps.get_model('profiles', 'CompanyMember')

    for profile in FounderProfile.objects.all():
        # Skip if they never submitted a company name
        if not profile.company_name:
            continue

        # 1. Generate the safe slug (e.g., "tech-nova")
        base_slug = slugify(profile.company_name)
        if not base_slug:
            base_slug = "company"

        slug = base_slug
        counter = 1
        # Guarantee 100% uniqueness
        while Company.objects.filter(slug=slug).exists():
            slug = f"{base_slug}-{counter}"
            counter += 1

        # 2. Create the Independent Company Profile
        company = Company.objects.create(
            name=profile.company_name,
            slug=slug,
            sector=profile.sector or 'Unspecified',
            location=profile.location or 'Unspecified',
            operating_since=profile.operating_since,
            mission_stmt=profile.mission_stmt or '',
            cover_image=profile.cover_image,
            logo=profile.logo,
            is_hiring=profile.is_hiring,
            looking_for=profile.looking_for or 'BUILDING'
        )

        # 3. Create the Membership Link (Make the user the OWNER)
        CompanyMember.objects.create(
            company=company,
            user=profile.user,
            role='OWNER',  # Maximum privileges
            job_title=profile.job_title or 'Founder',
            is_active=True
        )


class Migration(migrations.Migration):
    dependencies = [
        # Do not change this line. Django fills it automatically.
        ('profiles', '0022_company_remove_companymilestone_profile_and_more'),
    ]

    operations = [
        migrations.RunPython(migrate_company_data),
    ]