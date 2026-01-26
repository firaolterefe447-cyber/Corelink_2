#!/usr/bin/env bash
# Exit on error
set -o errexit

# 1. Install Python dependencies
pip install -r requirements.txt

# 2. Prepare Tailwind Directories
# We go into the theme folder to ensure relative paths work correctly
cd theme/static_src

# Clean up old files to prevent conflicts
rm -rf bin
rm -f package.json
rm -f package-lock.json

# Create bin directory
mkdir -p bin

# 3. Download Tailwind v3.4.17 (Standalone)
echo "⬇️ Downloading Tailwind v3.4.17..."
curl -L https://github.com/tailwindlabs/tailwindcss/releases/download/v3.4.17/tailwindcss-linux-x64 -o bin/tailwindcss

# Make it executable
chmod +x bin/tailwindcss

# 4. Build CSS (DIRECTLY)
# We run the binary directly instead of using 'python manage.py tailwind build'
# This bypasses the "NoneType" error you are seeing.
echo "🎨 Building CSS directly..."
./bin/tailwindcss -i src/input.css -o ../static/css/dist/styles.css --minify

# Return to project root
cd ../..

# 5. Collect Static Files
echo "📦 Collecting Static Files..."
python manage.py collectstatic --no-input --clear

# 6. Create Runtime Script (run.sh)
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