#!/usr/bin/env bash
# exit on error
set -o errexit

# 1. Install dependencies
pip install -r requirements.txt

# 2. DELETE the problematic JSON file on Render only
# This stops the "Invalid numeric literal" error permanently
rm -f theme/static_src/package.json

# 3. Build Tailwind CSS
# We use the direct binary path installed by pytailwindcss
tailwindcss -i theme/static_src/src/input.css -o theme/static/css/dist/styles.css --minify

# 4. Standard Django steps
python manage.py collectstatic --no-input
python manage.py migrate

# 5. Create Admin
python manage.py shell << END
from accounts.models import CustomUser
phone = "0911223344"
if not CustomUser.objects.filter(phone_number=phone).exists():
    CustomUser.objects.create_superuser(phone_number=phone, password="1234")
    print("CORE_LINK: Success!")
END