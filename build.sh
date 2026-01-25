#!/usr/bin/env bash
set -o errexit

# 1. Install dependencies
pip install -r requirements.txt

# 2. Build Tailwind CSS directly using the Python package
# This bypasses the Django-Tailwind/Node error completely
python -m tailwindcss -i ./theme/static_src/src/input.css -o ./theme/static/css/dist/styles.css --minify

# 3. Collect Static Files
python manage.py collectstatic --no-input

# 4. Database Migrations
python manage.py migrate

# 5. Create Admin Account
python manage.py shell << END
from accounts.models import CustomUser
phone = "0911223344"
if not CustomUser.objects.filter(phone_number=phone).exists():
    CustomUser.objects.create_superuser(phone_number=phone, password="1234")
    print("CORE_LINK: Admin account checked.")
END