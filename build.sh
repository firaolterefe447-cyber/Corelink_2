#!/usr/bin/env bash
# Exit on error
set -o errexit

# 1. Install Python dependencies
pip install -r requirements.txt

# 2. MANUAL TAILWIND BUILD
echo "🚀 Starting Manual Tailwind Build..."
cd theme/static_src

# Clean up binaries
rm -rf bin
mkdir -p bin

# Download Tailwind v3.4.17
echo "⬇️ Downloading Tailwind v3.4.17..."
curl -L https://github.com/tailwindlabs/tailwindcss/releases/download/v3.4.17/tailwindcss-linux-x64 -o bin/tailwindcss
chmod +x bin/tailwindcss

# Build CSS
echo "🎨 Compiling CSS..."
./bin/tailwindcss -i ./src/input.css -o ../static/css/dist/styles.css --minify

cd ../..

# 3. FORCE STATIC FILES UPDATE
echo "💣 Nuking old staticfiles folder..."
rm -rf staticfiles
mkdir -p staticfiles

echo "📦 Collecting Static Files..."
# We run collectstatic. It might complain about conflicts, BUT...
python manage.py collectstatic --no-input || true

echo "💪 FORCE COPYING IMAGES (Bypassing Conflicts)..."
# This command manually copies your images to the final folder.
# It guarantees the new lowercase filenames are used.
mkdir -p staticfiles/img
cp -r theme/static/img/* staticfiles/img/

# 4. Create Runtime Script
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