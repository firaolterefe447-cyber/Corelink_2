#!/usr/bin/env bash
# Exit on error
set -o errexit

# 1. Install Python dependencies
pip install -r requirements.txt

# 2. FIX: Force Install Tailwind v3.4.17 (Standalone)
# We delete the bin folder to remove any broken v4 files
rm -rf theme/static_src/bin
mkdir -p theme/static_src/bin

# We manually download the working v3 binary
echo "⬇️ Downloading Tailwind v3.4.17..."
curl -L https://github.com/tailwindlabs/tailwindcss/releases/download/v3.4.17/tailwindcss-linux-x64 -o theme/static_src/bin/tailwindcss

# Make it executable so Django can run it
chmod +x theme/static_src/bin/tailwindcss

# 3. Build Tailwind
# We run 'build', NOT 'install'. 'Install' would try to fetch v4 again.
echo "🎨 Building CSS..."
python manage.py tailwind build

# 4. Collect Static Files
echo "📦 Collecting Static Files..."
python manage.py collectstatic --no-input --clear

# 5. Create Runtime Script (run.sh)
# This handles the database connection when the server starts
echo "📝 Creating run.sh..."
cat << 'EOF' > run.sh
#!/bin/bash
set -e

echo "➡️  Running Database Migrations..."
python manage.py migrate

echo "➡️  Checking/Creating Admin User..."
python manage.py shell << END
from django.contrib.auth import get_user_model
User = get_user_model()
phone = "911223344"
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