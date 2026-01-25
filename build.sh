#!/usr/bin/env bash
set -o errexit

# Install python dependencies
pip install -r requirements.txt

# --- THE FIXES ---

# 1. Clean up any bad JSON/Node stuff from Windows
rm -f theme/static_src/package-lock.json

# 2. Install Tailwind binary (Removed --no-input)
python manage.py tailwind install

# 3. Build Tailwind (Removed --no-input)
python manage.py tailwind build

# 4. Standard Django deployment
python manage.py collectstatic --no-input
python manage.py migrate

# 5. Create Admin
python manage.py shell << END
from accounts.models import CustomUser
phone = "0911223344"
if not CustomUser.objects.filter(phone_number=phone).exists():
    CustomUser.objects.create_superuser(phone_number=phone, password="1234")
    print("CORE_LINK: Admin account checked.")
END