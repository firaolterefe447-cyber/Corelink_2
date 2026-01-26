#!/usr/bin/env bash
# ==============================================================================
# CORELINK ETHIOPIA - PRODUCTION BUILD SCRIPT
# ==============================================================================
# Description:
#   Automated build pipeline for Render.com.
#   1. Installs Python dependencies.
#   2. Manually installs standalone Tailwind CSS (No Node.js required).
#   3. Compiles frontend assets.
#   4. Collects Django static files (Admin + Theme).
#   5. Prepares runtime script.
# ==============================================================================

# Exit immediately if a command exits with a non-zero status.
set -o errexit
# Return the exit value of the last command in the pipeline that failed
set -o pipefail

echo "========================================"
echo "🚀 INITIALIZING BUILD PROCESS"
echo "========================================"

# ------------------------------------------------------------------------------
# 1. DEPENDENCY INSTALLATION
# ------------------------------------------------------------------------------
echo "📦 [1/5] Installing Python Dependencies..."
pip install -r requirements.txt
echo "✅ Dependencies installed."


# ------------------------------------------------------------------------------
# 2. MANUAL TAILWIND COMPILATION (NODE-FREE STRATEGY)
# ------------------------------------------------------------------------------
# We download the standalone binary to avoid installing Node.js/NPM on the server.
# This saves build minutes and reduces container size.
# ------------------------------------------------------------------------------
echo "🎨 [2/5] Starting Standalone Tailwind Build..."

# Define paths
TAILWIND_SRC_DIR="theme/static_src"
TAILWIND_BIN_DIR="$TAILWIND_SRC_DIR/bin"
TAILWIND_BIN="$TAILWIND_BIN_DIR/tailwindcss"
OUTPUT_CSS="theme/static/css/dist/styles.css"

# Ensure directories exist
mkdir -p "$TAILWIND_BIN_DIR"
mkdir -p "$(dirname "$OUTPUT_CSS")"

# Download Tailwind Linux Binary (v3.4.17) if not present
if [ ! -f "$TAILWIND_BIN" ]; then
    echo "⬇️  Downloading Tailwind CSS Binary (v3.4.17)..."
    curl -L "https://github.com/tailwindlabs/tailwindcss/releases/download/v3.4.17/tailwindcss-linux-x64" -o "$TAILWIND_BIN"
    chmod +x "$TAILWIND_BIN"
else
    echo "ℹ️  Tailwind Binary already exists. Skipping download."
fi

# Compile CSS
echo "🔨 Compiling Input CSS..."
"$TAILWIND_BIN" -i "$TAILWIND_SRC_DIR/src/input.css" -o "$OUTPUT_CSS" --minify

echo "✅ Tailwind CSS compiled successfully."


# ------------------------------------------------------------------------------
# 3. STATIC ASSET COLLECTION (THE ADMIN PAGE FIX)
# ------------------------------------------------------------------------------
echo "🗂️ [3/5] Collecting Static Files..."

# Clean old artifacts to prevent caching issues
rm -rf staticfiles

# Run Django collectstatic
# Note: We removed '|| true'. If this fails, the build MUST fail.
# This moves 'unfold' admin CSS and 'theme' CSS into 'staticfiles/'
python manage.py collectstatic --no-input --clear

echo "✅ Static files collected."


# ------------------------------------------------------------------------------
# 4. VERIFICATION & DIAGNOSTICS
# ------------------------------------------------------------------------------
echo "🔍 [4/5] Verifying Critical Assets..."

# Check for Admin CSS (Unfold)
if [ -f "staticfiles/unfold/css/styles.css" ] || [ -f "staticfiles/admin/css/base.css" ]; then
    echo "✅ SUCCESS: Admin CSS found."
else
    echo "❌ CRITICAL ERROR: Admin CSS is missing in staticfiles/!"
    echo "   The Admin panel will look like plain text."
    ls -la staticfiles/
fi

# Check for Compiled Tailwind CSS
if [ -f "staticfiles/css/dist/styles.css" ]; then
    echo "✅ SUCCESS: Theme CSS found."
else
    echo "⚠️ WARNING: Theme CSS missing. The frontend might look unstyled."
fi


# ------------------------------------------------------------------------------
# 5. DATABASE & RUNTIME PREPARATION
# ------------------------------------------------------------------------------
echo "⚙️ [5/5] Finalizing Runtime Configuration..."

# Create the start script
# This tells Render how to start the app after the build finishes.
cat << 'EOF' > run.sh
#!/bin/bash
set -e

echo "🔄 Running Database Migrations..."
python manage.py migrate --noinput

echo "🚀 Starting Gunicorn Server..."
# Using 4 workers for better concurrency
gunicorn config.wsgi:application --workers 4 --log-file -
EOF

chmod +x run.sh

echo "========================================"
echo "✅ BUILD COMPLETED SUCCESSFULLY"
echo "========================================"