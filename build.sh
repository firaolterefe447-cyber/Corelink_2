#!/usr/bin/env bash
# exit on error
set -o errexit

# 1. Install dependencies
pip install -r requirements.txt

# 2. DELETE the crashing JSON files immediately
# This stops the "Invalid numeric literal" error for good
rm -f theme/static_src/package.json
rm -f theme/static_src/package-lock.json

# 3. Build Tailwind CSS
# We add the --content flag to tell Tailwind where your HTML files are
# This fixes the "unknown utility class" error
tailwindcss -i theme/static_src/src/input.css -o theme/static/css/dist/styles.css --content "./**/templates/**/*.html" --minify

# 4. Standard Django deployment
python manage.py collectstatic --no-input
python manage.py migrate

# 5. Create Admin
python manage.py shell << END
from accounts.models import CustomUser
phone = "0911223344"
if not CustomUser.objects.filter(phone_number=phone).exists():
    CustomUser.objects.create_superuser(phone_number=phone, password="1234")
    print("CORE_LINK: Admin account created successfully!")
END