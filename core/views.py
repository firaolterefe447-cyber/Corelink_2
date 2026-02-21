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

import json
import logging
import secrets
import requests
import threading
from django.http import HttpResponse
from django.views.decorators.csrf import csrf_exempt
from django.conf import settings
from django.contrib.auth import get_user_model
from django.db import close_old_connections

logger = logging.getLogger(__name__)
User = get_user_model()

import json
import logging
import secrets
import requests
from django.http import HttpResponse
from django.views.decorators.csrf import csrf_exempt
from django.conf import settings
from django.contrib.auth import get_user_model

logger = logging.getLogger(__name__)
User = get_user_model()


def send_telegram_message(chat_id, text, reply_markup=None):
    """Sends a professionally formatted message to the user."""
    url = f"https://api.telegram.org/bot{settings.TELEGRAM_BOT_TOKEN}/sendMessage"
    payload = {
        'chat_id': chat_id,
        'text': text,
        'parse_mode': 'HTML',
        'disable_web_page_preview': True
    }
    if reply_markup:
        payload['reply_markup'] = reply_markup

    try:
        # 5-second timeout ensures Django never hangs if Telegram servers are slow
        requests.post(url, json=payload, timeout=5)
    except Exception as e:
        logger.error(f"Telegram Delivery Error: {e}")


@csrf_exempt
def telegram_webhook(request):
    """Main webhook receiver. Synchronous for guaranteed execution."""
    if request.method != 'POST':
        return HttpResponse("OK")

    try:
        data = json.loads(request.body)

        # 🛑 SAFETY FIX: Telegram sends different update types (like 'edited_message').
        # If it's not a standard 'message', we safely ignore it to prevent crashes.
        message = data.get('message')
        if not message:
            return HttpResponse("OK")

        chat_id = message.get('chat', {}).get('id')
        from_user_id = message.get('from', {}).get('id')
        text = message.get('text', '').strip()

        if not chat_id:
            return HttpResponse("OK")

        # ---------------------------------------------------------
        # 1. INITIAL OUTREACH: Professional & Explicit Instructions
        # ---------------------------------------------------------
        if text in ['/start', '/help']:
            keyboard = {
                'keyboard': [[{'text': "📱 Verify My Phone Number", 'request_contact': True}]],
                'resize_keyboard': True,
                'one_time_keyboard': True
            }

            welcome_text = (
                "<b>Welcome to the CoreLink Community Bot.</b>\n\n"
                "To securely reset your 4-digit platform PIN, we must verify your identity.\n\n"
                "<b>Important Requirement:</b>\n"
                "For security purposes, the phone number attached to this Telegram account <b>must exactly match</b> the phone number you registered with on CoreLink. "
                "If you are using a different number, this automated reset will not work.\n\n"
                "Please share your contact details using the button below to proceed."
            )
            send_telegram_message(chat_id, welcome_text, reply_markup=keyboard)

        # ---------------------------------------------------------
        # 2. VERIFICATION & PIN RESET (Strict 4-Digit Logic)
        # ---------------------------------------------------------
        elif 'contact' in message:
            contact = message['contact']
            contact_user_id = contact.get('user_id')
            phone = contact.get('phone_number', '').replace('+', '').replace(' ', '')

            # Enforce strict contact ownership (Prevent spoofing)
            if from_user_id != contact_user_id:
                send_telegram_message(
                    chat_id,
                    "<b>Security Notice:</b>\nIdentity verification failed. You may only authenticate using the phone number registered to your own Telegram account."
                )
                return HttpResponse("OK")

            try:
                # Match user by last 9 digits (accommodates standard Ethiopian numbering formats)
                user = User.objects.get(phone_number__endswith=phone[-9:])

                # Generate a cryptographically secure 4-digit PIN (1000-9999)
                new_pass = str(secrets.randbelow(9000) + 1000)

                # Update the database securely
                user.set_password(new_pass)
                user.save()

                success_text = (
                    f"<b>Verification Successful.</b>\n\n"
                    f"Welcome back to CoreLink, <b>{user.get_full_name() or 'Member'}</b>.\n\n"
                    f"Your new 4-digit login PIN is:\n"
                    f"<code>{new_pass}</code> (Tap to copy)\n\n"
                    f"You may now access the platform. We recommend updating this PIN in your account settings after logging in."
                )

                inline_keyboard = {
                    'remove_keyboard': True,
                    'inline_keyboard': [[
                        {'text': "Access CoreLink Portal", 'url': "https://corelink.et/login/"}
                    ]]
                }

                send_telegram_message(chat_id, success_text, reply_markup=inline_keyboard)

            except User.DoesNotExist:
                send_telegram_message(
                    chat_id,
                    "<b>Account Not Found.</b>\n\n"
                    "We could not match this Telegram phone number with an active CoreLink member profile. "
                    "Please ensure you are using the exact phone number associated with your registration.\n\n"
                    "If you require further assistance, please contact community administration."
                )
            except User.MultipleObjectsReturned:
                logger.error(f"Data Integrity Issue: Multiple accounts for phone {phone}")
                send_telegram_message(
                    chat_id,
                    "<b>System Notice:</b>\nWe detected a conflict with your contact information. Please reach out to the platform administrators to resolve this."
                )

        # ---------------------------------------------------------
        # 3. UNRECOGNIZED INPUT (Handles Random Chat)
        # ---------------------------------------------------------
        else:
            send_telegram_message(
                chat_id,
                "This automated service is reserved for password resets.\n\nPlease type /start to begin the verification process."
            )

    except Exception as e:
        logger.error(f"Webhook Receiver Error: {e}", exc_info=True)
        # If the database or code breaks, tell the user politely instead of staying silent.
        if 'chat_id' in locals() and chat_id:
            send_telegram_message(
                chat_id,
                "<b>Service Update:</b>\nThe system is currently processing updates or experiencing high load. Please try again shortly."
            )

    # ALWAYS return a 200 OK to Telegram to stop it from retrying/crashing
    return HttpResponse("OK")