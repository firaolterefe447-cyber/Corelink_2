#!/usr/bin/env bash
# Exit on error
set -o errexit

# 1. Install Python dependencies
pip install -r requirements.txt

# 2. MANUAL TAILWIND BUILD (Bypasses Django-Tailwind entirely)
echo "🚀 Starting Manual Tailwind Build..."

# Go to the source folder
cd theme/static_src

# Clean up old binaries
rm -rf bin
mkdir -p bin

# Download Tailwind v3.4.17 (The specific version that works)
echo "⬇️ Downloading Tailwind v3.4.17..."
curl -L https://github.com/tailwindlabs/tailwindcss/releases/download/v3.4.17/tailwindcss-linux-x64 -o bin/tailwindcss

# Make it executable
chmod +x bin/tailwindcss

# Run the build DIRECTLY (Fixes the "NoneType" error)
echo "🎨 Compiling CSS..."
./bin/tailwindcss -i ./src/input.css -o ../static/css/dist/styles.css --minify

# Go back to root
cd ../..

# 3. Collect Static Files (Fixes "Skipped Files" & "Messy Admin")
# The --clear flag deletes the old folder so 'skipped' errors are impossible
echo "📦 Collecting Static Files..."
python manage.py collectstatic --no-input --clear

# 4. Create Runtime Script (Fixes 500 Error on Login)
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