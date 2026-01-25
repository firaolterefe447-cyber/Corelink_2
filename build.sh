#!/usr/bin/env bash
# exit on error
set -o errexit

# 1. Install all the tools from your list
pip install -r requirements.txt

# 2. Build your Tailwind CSS (This is crucial for your 'theme' app!)
python manage.py tailwind build

# 3. Collect images (Favicon & Hero) into one folder
python manage.py collectstatic --no-input

# 4. Update the Database
python manage.py migrate