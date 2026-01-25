#!/usr/bin/env bash
set -o errexit

pip install -r requirements.txt

# 1. Download the standalone Tailwind binary for Linux
python manage.py tailwind install --no-input

# 2. Build the CSS without needing Node/NPM
python manage.py tailwind build --no-input

# 3. Standard Django stuff
python manage.py collectstatic --no-input
python manage.py migrate

# 4. Create your Admin
python manage.py shell << END
from accounts.models import CustomUser
phone = "0911223344"
if not CustomUser.objects.filter(phone_number=phone).exists():
    CustomUser.objects.create_superuser(phone_number=phone, password="1234")
    print("CORE_LINK: Superuser created!")
END