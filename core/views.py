from django.shortcuts import render
# core/views.py
from django.shortcuts import render, get_object_or_404

def index_view(request):
    """
    The Landing Page.
    Renders the static HTML entry point.
    """
    return render(request, 'index.html')


# core/views.py

import json
import requests
import random
import logging
from django.conf import settings
from django.http import HttpResponse
from django.views.decorators.csrf import csrf_exempt
from django.contrib.auth import get_user_model
from django.core.cache import cache  # We use this to temporarily save the OTP

# Get your custom user model (CustomUser)
User = get_user_model()
logger = logging.getLogger(__name__)

import json
import requests
import random
import string
import logging
from django.conf import settings
from django.http import HttpResponse
from django.views.decorators.csrf import csrf_exempt
from django.contrib.auth import get_user_model

# Use your CustomUser model
User = get_user_model()
logger = logging.getLogger(__name__)


# ------------------------------------------------------------------------------
# 1. HELPER: Send Message to Telegram
# ------------------------------------------------------------------------------
import json
import requests
import random
import logging
from django.conf import settings
from django.http import HttpResponse
from django.views.decorators.csrf import csrf_exempt
from django.contrib.auth import get_user_model

User = get_user_model()
logger = logging.getLogger(__name__)


def send_telegram_message(chat_id, text, reply_markup=None):
    url = f"https://api.telegram.org/bot{settings.TELEGRAM_BOT_TOKEN}/sendMessage"
    payload = {'chat_id': chat_id, 'text': text}
    if reply_markup:
        payload['reply_markup'] = reply_markup
    try:
        requests.post(url, json=payload)
    except Exception as e:
        logger.error(f"Telegram Error: {e}")


@csrf_exempt
def telegram_webhook(request):
    if request.method == 'POST':
        try:
            data = json.loads(request.body)
            message = data.get('message', {})
            chat_id = message.get('chat', {}).get('id')

            if not chat_id:
                return HttpResponse("OK")

            # 1. Start Command
            if message.get('text') == '/start':
                keyboard = {
                    'keyboard': [[{'text': "📱 Share My Phone Number", 'request_contact': True}]],
                    'resize_keyboard': True,
                    'one_time_keyboard': True
                }
                send_telegram_message(chat_id,
                                      "Welcome to CoreLink! 🔐\nTo recover your password, please share your phone number.  To recover password  you telegram account phone number and the one you used for corelink should be the same!   ",
                                      reply_markup=keyboard)

            # 2. Contact Shared
            elif 'contact' in message:
                phone = message['contact']['phone_number'].replace('+', '').replace(' ', '')

                try:
                    # Match user by last 9 digits (robust for Ethiopia +251 vs 09)
                    user = User.objects.get(phone_number__contains=phone[-9:])

                    # Generate 4-digit password
                    new_pass = str(random.randint(1000, 9999))

                    # Set as PERMANENT password
                    user.set_password(new_pass)
                    user.save()

                    send_telegram_message(chat_id,
                                          f"✅ Account Found: {user.full_name}\n\nYour new permanent password is: {new_pass}\n\nYou can use this to login at corelink.et now.")

                    # Remove the keyboard
                    send_telegram_message(chat_id, "Login here: https://corelink.et/login/",
                                          reply_markup={'remove_keyboard': True})

                except User.DoesNotExist:
                    send_telegram_message(chat_id, "❌ No account found for this number on CoreLink.")

        except Exception as e:
            logger.error(f"Webhook Error: {e}")

    return HttpResponse("OK")