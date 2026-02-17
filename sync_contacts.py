from django.core.management.base import BaseCommand
from django.db import transaction
# CHANGE 'your_app_name' TO THE ACTUAL NAME OF YOUR APP WHERE THE MODELS ARE
from accounts.models import CustomUser, UniversalContactMethod


class Command(BaseCommand):
    help = 'Syncs User Phone and Telegram fields to the UniversalContactMethod table'

    def handle(self, *args, **options):
        self.stdout.write(self.style.WARNING('Starting contact synchronization...'))

        users = CustomUser.objects.all()
        phone_count = 0
        telegram_count = 0

        # We use a transaction to ensure database integrity, though strictly
        # get_or_create is safe on its own.
        with transaction.atomic():
            for user in users:
                # ------------------------------------------------
                # 1. SYNC PHONE NUMBER
                # ------------------------------------------------
                if user.phone_number:
                    # get_or_create ensures we don't add duplicates
                    obj, created = UniversalContactMethod.objects.get_or_create(
                        user=user,
                        type="Phone",
                        defaults={'value': user.phone_number}
                    )

                    # If the record existed but the number changed, update it (Optional logic)
                    if not created and obj.value != user.phone_number:
                        obj.value = user.phone_number
                        obj.save()
                        self.stdout.write(f"Updated Phone for {user.email}")
                    elif created:
                        phone_count += 1

                # ------------------------------------------------
                # 2. SYNC TELEGRAM HANDLE
                # ------------------------------------------------
                if user.telegram_handle:
                    obj, created = UniversalContactMethod.objects.get_or_create(
                        user=user,
                        type="Telegram",
                        defaults={'value': user.telegram_handle}
                    )

                    if not created and obj.value != user.telegram_handle:
                        obj.value = user.telegram_handle
                        obj.save()
                        self.stdout.write(f"Updated Telegram for {user.email}")
                    elif created:
                        telegram_count += 1

        self.stdout.write(self.style.SUCCESS('--------------------------------------'))
        self.stdout.write(self.style.SUCCESS(f'Successfully Processed {users.count()} users.'))
        self.stdout.write(self.style.SUCCESS(f'Created {phone_count} new Phone entries.'))
        self.stdout.write(self.style.SUCCESS(f'Created {telegram_count} new Telegram entries.'))
        self.stdout.write(self.style.SUCCESS('--------------------------------------'))