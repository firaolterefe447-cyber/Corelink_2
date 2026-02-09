import logging
from django.shortcuts import render, redirect
from django.contrib.auth import authenticate, login, logout
from django.db import transaction, IntegrityError
from django.views.decorators.http import require_http_methods
from django.contrib import messages
from django.utils.http import url_has_allowed_host_and_scheme

# IMPORT FORMS
from .forms import (
    UserLoginForm,
    ExpertApplicationForm,
    VisionaryApplicationForm,
    FounderApplicationForm,
    CommunityContributorForm
)

# Setup Logger for Production Debugging
logger = logging.getLogger(__name__)

# ==============================================================================
# ONBOARDING CONTROLLERS (The Application Flow)
# ==============================================================================

def join_gate_view(request):
    """
    Entry point for the CoreLink ecosystem.
    """
    if request.user.is_authenticated:
        return redirect('dashboard')
    return render(request, 'auth/join_gate.html')


def application_success_view(request):
    """
    The 'Waiting Room' page.
    Users are redirected here after submitting their application.
    """
    return render(request, 'auth/application_success.html')


@transaction.atomic
def apply_expert_view(request):
    """
    Handles Expert Registration.
    CRITICAL: Uses atomic transaction to ensure User and Application
    are created together or not at all.
    """
    if request.method == 'POST':
        form = ExpertApplicationForm(request.POST, request.FILES)
        if form.is_valid():
            try:
                # The form.save() method should handle User creation + Application linking
                form.save()
                messages.success(request, "Application Received! We will review your CV shortly.")
                return redirect('application_success')
            except Exception as e:
                # Log the specific error for backend debugging
                logger.error(f"Expert Application Failed: {str(e)}")
                messages.error(request, "An internal error occurred. Please try again.")
        else:
            messages.error(request, "Please correct the errors below.")
    else:
        form = ExpertApplicationForm()

    return render(request, 'auth/apply_expert.html', {'form': form})


@transaction.atomic
def apply_visionary_view(request):
    """
    Handles Visionary Registration.
    """
    if request.method == 'POST':
        form = VisionaryApplicationForm(request.POST)
        if form.is_valid():
            try:
                form.save()
                messages.success(request, "Vision Statement Received. Welcome to the queue.")
                return redirect('application_success')
            except Exception as e:
                logger.error(f"Visionary Application Failed: {str(e)}")
                messages.error(request, "An internal error occurred. Please try again.")
        else:
            messages.error(request, "Please correct the errors below.")
    else:
        form = VisionaryApplicationForm()

    return render(request, 'auth/apply_visionary.html', {'form': form})


@transaction.atomic
def apply_founder_view(request):
    """
    Handles Founder Registration.
    """
    if request.method == 'POST':
        form = FounderApplicationForm(request.POST)
        if form.is_valid():
            try:
                form.save()
                messages.success(request, "Company Profile Received. We will review your pitch.")
                return redirect('application_success')
            except Exception as e:
                logger.error(f"Founder Application Failed: {str(e)}")
                messages.error(request, "An internal error occurred. Please try again.")
        else:
            messages.error(request, "Please correct the errors below.")
    else:
        form = FounderApplicationForm()

    return render(request, 'auth/apply_founder.html', {'form': form})


def apply_contributor_view(request):
    """
    Handles Volunteer Registration.
    Note: Usually doesn't create a User account, so atomic might not be strictly necessary
    unless the form is complex, but good practice to keep logic consistent.
    """
    if request.method == 'POST':
        form = CommunityContributorForm(request.POST)
        if form.is_valid():
            try:
                form.save()
                messages.success(request, "Thank you! We will contact you on Telegram.")
                return redirect('application_success')
            except Exception as e:
                logger.error(f"Contributor Application Failed: {str(e)}")
                messages.error(request, "An internal error occurred.")
        else:
            messages.error(request, "Please check your input.")
    else:
        form = CommunityContributorForm()

    return render(request, 'auth/apply_contributor.html', {'form': form})


# ==============================================================================
# AUTHENTICATION CONTROLLERS
# ==============================================================================

@require_http_methods(["GET", "POST"])
def login_view(request):
    """
    Secure Login Handler:
    Strictly blocks unverified users with an 'Under Review' message.
    """
    # 1. If already logged in, go to dashboard
    if request.user.is_authenticated:
        return redirect('dashboard')

    if request.method == 'POST':
        form = UserLoginForm(request.POST)

        if form.is_valid():
            phone = form.cleaned_data.get('phone_number')
            password = form.cleaned_data.get('password')

            # 2. Check credentials
            user = authenticate(request, username=phone, password=password)

            if user is not None:
                # ---------------------------------------------------------
                # 🔒 SECURITY CHECK: VERIFICATION STATUS
                # ---------------------------------------------------------
                # If the user exists but is NOT verified, we stop here.
                # We check if status is NOT 'VERIFIED' (and allow superusers just in case)
                if user.verification_status != 'VERIFIED' and not user.is_superuser:
                    # ⛔ STOP: Do not log them in. Show the message.
                    messages.warning(request, "Your profile is under review. You cannot login until verified.")
                    return render(request, 'auth/login.html', {'form': form})

                # ---------------------------------------------------------

                # 3. If Active (Deactivated by Admin manually)
                if not user.is_active:
                    messages.error(request, "This account has been deactivated.")
                    return render(request, 'auth/login.html', {'form': form})

                # 4. Success: Log them in
                login(request, user)

                # 5. Redirect safely
                next_url = request.GET.get('next')
                if next_url and url_has_allowed_host_and_scheme(next_url, allowed_hosts=None):
                    return redirect(next_url)
                return redirect('dashboard')

            else:
                # Password/Phone incorrect
                messages.error(request, "Invalid phone number or password.")
        else:
            messages.error(request, "Please check your phone number format.")
    else:
        form = UserLoginForm()

    return render(request, 'auth/login.html', {'form': form})

def logout_view(request):
    """
    Terminates session and redirects to home.
    """
    logout(request)
    messages.info(request, "You have been logged out.")
    return redirect('home')