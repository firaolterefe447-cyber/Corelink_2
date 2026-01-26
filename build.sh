#!/usr/bin/env bash
# Exit on error
set -o errexit

# 1. Install Python dependencies
pip install -r requirements.txt

# 2. Build Tailwind using NPM (Fixes Plugin & Version issues)
echo "🚀 Building Tailwind CSS via NPM..."

# Go into the source folder where package.json lives
cd theme/static_src

# Install dependencies from package.json (Ensures Tailwind v3 + Plugins)
# We use 'npm ci' for a clean, reliable install based on the lockfile
npm install

# Build the CSS using the script defined in package.json
npm run build

# Go back to the main folder
cd ../..

# 3. Collect Static Files
# The CSS file was just created above, now we collect it
echo "📦 Collecting Static Files..."
python manage.py collectstatic --no-input --clear

# 4. Create Runtime Script (run.sh)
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