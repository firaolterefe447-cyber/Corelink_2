#!/usr/bin/env bash
# exit on error
set -o errexit

# 1. Install Python dependencies
pip install -r requirements.txt

# 2. FIX: Manually download Tailwind CSS v3.4.17
# We do this to avoid downloading the incompatible v4.0 and to skip using npm/node
echo "Downloading Tailwind v3.4.17..."
mkdir -p theme/static_src/bin/
curl -L https://github.com/tailwindlabs/tailwindcss/releases/download/v3.4.17/tailwindcss-linux-x64 -o theme/static_src/bin/tailwindcss
chmod +x theme/static_src/bin/tailwindcss

# 3. Clean up potential conflict files (fixes parse errors)
rm -f theme/static_src/package.json
rm -f theme/static_src/package-lock.json

# 4. Build Tailwind
# We use the management command because we manually placed the binary in the correct folder above.
# This ensures it uses your settings.py configuration correctly.
python manage.py tailwind build

# 5. Standard Django deployment
python manage.py collectstatic --no-input
python manage.py migrate

# 6. Create Admin (Idempotent check included)
python manage.py shell << END
from accounts.models import CustomUser
import os

phone = "0911223344"
# Check if user exists to prevent errors on re-deploy
if not CustomUser.objects.filter(phone_number=phone).exists():
    CustomUser.objects.create_superuser(phone_number=phone, password="1234")
    print("CORE_LINK: Admin account created successfully!")
else:
    print("CORE_LINK: Admin account already exists.")
END