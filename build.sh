#!/usr/bin/env bash
# exit on error
set -o errexit

# 1. Install Python dependencies
pip install -r requirements.txt

# 2. TAILWIND FIX: Manually download Tailwind CSS v3.4.17
# We do this to avoid the broken v4.0 auto-update and avoid using npm
echo "Downloading Tailwind v3.4.17..."
mkdir -p theme/static_src/bin/
curl -L https://github.com/tailwindlabs/tailwindcss/releases/download/v3.4.17/tailwindcss-linux-x64 -o theme/static_src/bin/tailwindcss
chmod +x theme/static_src/bin/tailwindcss

# 3. Clean up conflict files (fixes JSON parse errors)
rm -f theme/static_src/package.json
rm -f theme/static_src/package-lock.json

# 4. Build Tailwind and Static Files
# (Note: We do NOT run migrate here anymore)
python manage.py tailwind build
python manage.py collectstatic --no-input

# 5. Create a runtime script for the Start Command
# This script will run every time the server starts, having full DB access.
cat << 'EOF' > run.sh
#!/bin/bash
set -e

echo "➡️  Running Database Migrations..."
python manage.py migrate

echo "➡️  Checking/Creating Admin User..."
python manage.py shell << END
from accounts.models import CustomUser
phone = "0911223344"
try:
    if not CustomUser.objects.filter(phone_number=phone).exists():
        CustomUser.objects.create_superuser(phone_number=phone, password="1234")
        print("✅ Admin account created successfully!")
    else:
        print("ℹ️  Admin account already exists.")
except Exception as e:
    print(f"⚠️  Error creating admin: {e}")
END

echo "➡️  Starting Gunicorn..."
# IMPORTANT: Ensure 'Core_Link.wsgi' matches your project folder name
gunicorn Core_Link.wsgi:application --log-file -
EOF

