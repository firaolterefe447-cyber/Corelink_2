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
# Using -f to fail silently if download is blocked
curl -L https://github.com/tailwindlabs/tailwindcss/releases/download/v3.4.17/tailwindcss-linux-x64 -o bin/tailwindcss
chmod +x bin/tailwindcss

echo "🎨 Compiling CSS..."
./bin/tailwindcss -i ./src/input.css -o ../static/css/dist/styles.css --minify
cd ../..

# 3. STATIC FILES SETUP
echo "💣 Cleaning old static files..."
rm -rf staticfiles
mkdir -p staticfiles

# IMPORTANT: Copy your custom assets into the THEME static folder
# so collectstatic can find them properly.
echo "📦 Collecting Static Files..."
# We run collectstatic. It will grab Admin styles + your Compiled Tailwind CSS
python manage.py collectstatic --no-input --clear

# 4. Create Runtime Script
echo "📝 Creating run.sh..."
cat << 'EOF' > run.sh
#!/bin/bash
set -e
echo "➡️  Running Database Migrations..."
python manage.py migrate
echo "➡️  Starting Server..."
gunicorn config.wsgi:application --log-file -
EOF
chmod +x run.sh