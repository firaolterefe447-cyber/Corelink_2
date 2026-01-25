#!/usr/bin/env bash
# exit on error
set -o errexit

# 1. Install dependencies
pip install -r requirements.txt

# 2. FORCE Permissions fix for any tailwind binaries found
find . -name "tailwind-*" -exec chmod +x {} +

# 3. Build Tailwind CSS
# We try the standard way, and if it fails, we use the python-specific way
python manage.py tailwind build || python -m tailwindcss -i ./theme/static_src/src/input.css -o ./theme/static/css/dist/styles.css --minify

# 4. Collect static files
python manage.py collectstatic --no-input

# 5. Database migrations
python manage.py migrate

# 6. Admin Auto-Creation
python manage.py shell << END
from accounts.models import CustomUser
phone = "0911223344"
if not CustomUser.objects.filter(phone_number=phone).exists():
    CustomUser.objects.create_superuser(phone_number=phone, password="1234")
    print("CORE_LINK: Superuser created successfully!")
else:
    print("CORE_LINK: Superuser already exists.")
END