#!/usr/bin/env bash
# Exit on error
set -o errexit

# 1. Install Python dependencies
pip install -r requirements.txt

# 2. MANUAL TAILWIND BUILD
echo "🚀 Starting Manual Tailwind Build..."
cd theme/static_src
rm -rf bin
mkdir -p bin
echo "⬇️ Downloading Tailwind v3.4.17..."
curl -L https://github.com/tailwindlabs/tailwindcss/releases/download/v3.4.17/tailwindcss-linux-x64 -o bin/tailwindcss
chmod +x bin/tailwindcss
echo "🎨 Compiling CSS..."
./bin/tailwindcss -i ./src/input.css -o ../static/css/dist/styles.css --minify
cd ../..

# 3. FORCE STATIC FILES (The Nuclear Option)
echo "💣 DELETING old staticfiles folder..."
rm -rf staticfiles
mkdir -p staticfiles

echo "📦 Collecting Static Files..."
# We allow this to fail slightly with '|| true' so the script continues
python manage.py collectstatic --no-input --clear || true

echo "💪 MANUALLY COPYING IMAGES..."
# This forces the images from your theme folder into the server folder
cp -r theme/static/* staticfiles/

# 4. DEBUG: PRINT FILE LIST (Check logs for this!)
echo "🔍 DEBUG: Checking file names in staticfiles/img..."
ls -la staticfiles/img/ || echo "No img folder found"

# 5. Create Runtime Script
echo "📝 Creating run.sh..."
cat << 'EOF' > run.sh
#!/bin/bash
set -e
echo "➡️  Running Database Migrations..."
python manage.py migrate
echo "➡️  Creating Admin..."
python manage.py shell << END
from django.contrib.auth import get_user_model
User = get_user_model()
if not User.objects.filter(phone_number="911111111").exists():
    User.objects.create_superuser("0911223344", "1234")
END
echo "➡️  Starting Server..."
gunicorn config.wsgi:application --log-file -
EOF
chmod +x run.sh