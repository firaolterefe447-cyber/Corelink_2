#!/usr/bin/env bash
# exit on error
set -o errexit

# 1. Install all Python dependencies
pip install -r requirements.txt

# 2. Fix Permissions for Tailwind (Crucial for the 'Permission Denied' error)
# This gives the Linux server permission to run the Tailwind compiler
find . -name "tailwind-linux-x64" -exec chmod +x {} +

# 3. Build Tailwind CSS
# We use the 'build' command from your theme app
python manage.py tailwind build

# 4. Collect Static Files (Favicon, Hero images, CSS)
python manage.py collectstatic --no-input

# 5. Apply Database Migrations
python manage.py migrate

# 6. Create Admin Account Automatically
# We use a 4-digit password as requested.
python manage.py shell << END
from accounts.models import CustomUser
phone = "0911223344"
if not CustomUser.objects.filter(phone_number=phone).exists():
    CustomUser.objects.create_superuser(phone_number=phone, password="1234")
    print("CORE_LINK: Superuser created successfully!")
else:
    print("CORE_LINK: Superuser already exists.")
END