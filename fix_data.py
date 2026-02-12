from django.db import transaction
# Corrected App Name: 'accounts' instead of 'users'
from accounts.models import CustomUser, UniversalContactMethod, ApplicationRequest
from profiles.models import VisionaryProfile


def run_fix():
    print(">>> STARTING DATA FIX...")

    # 1. Get Visionary Users
    # We use 'accounts' app logic here
    try:
        visionaries = CustomUser.objects.filter(role=CustomUser.Role.VISIONARY)
    except AttributeError:
        # Fallback if Role enum is not accessible directly
        visionaries = CustomUser.objects.filter(role='VISIONARY')

    print(f">>> Found {visionaries.count()} Visionaries to process.")

    for user in visionaries:
        with transaction.atomic():
            # --- A. FIX CONTACTS (Phone & Telegram) ---

            # 1. Phone
            if user.phone_number:
                UniversalContactMethod.objects.get_or_create(
                    user=user,
                    type="Phone",
                    defaults={'value': user.phone_number}
                )

            # 2. Telegram
            if user.telegram_handle:
                UniversalContactMethod.objects.get_or_create(
                    user=user,
                    type="Telegram",
                    defaults={'value': user.telegram_handle}
                )

            # --- B. FIX FIELD OF INTEREST ---
            try:
                if hasattr(user, 'visionary_profile'):
                    profile = user.visionary_profile

                    # Only fix if it's currently empty
                    if not profile.field_of_interest:
                        # Check the backup (ApplicationRequest)
                        app_req = ApplicationRequest.objects.filter(user=user).first()

                        if app_req and app_req.submission_data:
                            found_interest = app_req.submission_data.get('field_of_interest')

                            if found_interest:
                                profile.field_of_interest = found_interest
                                profile.save()
                                print(f"   [FIXED] Restored interest for {user.full_name}: {found_interest}")
            except Exception as e:
                print(f"   [ERROR] Could not fix profile for {user.id}: {e}")

    print(">>> MIGRATION COMPLETE")


# Run the function
run_fix()