#!/usr/bin/env bash
# exit on error
set -o errexit

# 1. Install dependencies
pip install -r requirements.txt

# 2. Fix Tailwind v4 Bug by downloading v3 manually
echo "Downloading Tailwind v3.4.17..."
mkdir -p theme/static_src/bin/
curl -L https://github.com/tailwindlabs/tailwindcss/releases/download/v3.4.17/tailwindcss-linux-x64 -o theme/static_src/bin/tailwindcss
chmod +x theme/static_src/bin/tailwindcss

# 3. Clean and Build CSS
rm -f theme/static_src/package.json
rm -f theme/static_src/package-lock.json
python manage.py tailwind build

# 4. Collect Static Files (The --clear flag is crucial for fixing the "Messy Admin")
python manage.py collectstatic --no-input --clear

# 5. Create the Runtime Script
# This runs EVERY time the server starts to ensure the DB works
cat << 'EOF' > run.sh
#!/bin/bash
set -e

echo "➡️  Running Database Migrations..."
python manage.py migrate

echo "➡️  Checking/Creating Superuser..."
# This script creates the admin user if it doesn't exist
python manage.py shell << END
from django.contrib.auth import get_user_model
User = get_user_model()
phone = "+251911223344"
if not User.objects.filter(phone_number=phone).exists():
    User.objects.create_superuser(phone_number=phone, password="1234")
    print("✅ Admin created")
else:
    print("ℹ️ Admin exists")
END

echo "➡️  Starting Server..."
gunicorn config.wsgi:application --log-file -
EOF

chmod +x run.sh