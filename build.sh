#!/usr/bin/env bash
# exit on error
set -o errexit

pip install -r requirements.txt
python manage.py tailwind build
python manage.py collectstatic --no-input
python manage.py migrate

# Create the specific Admin for CoreLink Ethiopia
python manage.py shell << END
from accounts.models import CustomUser
phone = "0911223344" # Put your phone number here
if not CustomUser.objects.filter(phone_number=phone).exists():
    CustomUser.objects.create_superuser(phone_number=phone, password="1234")
    print("Superuser created successfully!")
else:
    print("Superuser already exists.")
END