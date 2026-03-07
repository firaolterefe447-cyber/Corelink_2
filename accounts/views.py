import logging
from django.shortcuts import render, redirect
from django.contrib.auth import authenticate, login, logout
from django.db import transaction
from django.views.decorators.http import require_http_methods
from django.contrib import messages
from django.utils.http import url_has_allowed_host_and_scheme
from django.conf import settings
from django.contrib.auth.decorators import login_required
from django.views.decorators.http import require_POST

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
                user = form.save()

                # Auto-login Expert and redirect directly to dashboard
                login(request, user)
                messages.success(request, "Welcome! Your expert account is ready.")
                return redirect('dashboard')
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
                user = form.save()

                # Auto-login Visionary and redirect directly to dashboard
                login(request, user)
                messages.success(request, "Welcome! Your visionary account is ready.")
                return redirect('dashboard')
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
    Initializes User, Founder Profile, Company, and Company Membership.
    """
    if request.method == 'POST':
        form = FounderApplicationForm(request.POST)
        if form.is_valid():
            try:
                # The form.save() now handles User + Profile + Company + Membership
                user = form.save()
                messages.success(request, "Application submitted! Your company and profile have been initialized.")
                return redirect('application_success')
            except Exception as e:
                logger.error(f"Founder Application Critical Failure: {str(e)}")
                messages.error(request, f"Error: {str(e)}")
        else:
            messages.error(request, "Please correct the errors below.")
    else:
        form = FounderApplicationForm()

    return render(request, 'auth/apply_founder.html', {'form': form})


def apply_contributor_view(request):
    """
    Handles Volunteer/Contributor Registration.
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
    Handles phone-based authentication.
    Verifies the Ethiopian phone format and 4-digit PIN against
    the verified status of the user profile.
    """
    if request.user.is_authenticated:
        return redirect('dashboard')

    if request.method == 'POST':
        form = UserLoginForm(request.POST)
        if form.is_valid():
            # Get normalized phone from the form's clean method
            phone_number = form.cleaned_data.get('phone_number')
            password = form.cleaned_data.get('password')

            # Django authenticate checks the USERNAME_FIELD (phone_number)
            user = authenticate(request, username=phone_number, password=password)

            if user is not None:
                # Admission review check - ONLY block unverified Founders
                if not user.is_verified and user.role == 'FOUNDER':
                    messages.error(request,
                                   "Your profile is currently under review. Our admission team will reach out to you soon with an acceptance message, after which you can log in.")
                    return render(request, 'auth/login.html', {'login_form': form})

                # Log the user in (Visionaries, Experts, and verified Founders pass through here)
                login(request, user)
                messages.info(request, f"Welcome back, {user.full_name or phone_number}.")

                # Smart Redirect (Sends them to the page they were trying to access before logging in)
                next_url = request.POST.get('next') or request.GET.get('next')
                if next_url and url_has_allowed_host_and_scheme(url=next_url, allowed_hosts={request.get_host()}):
                    return redirect(next_url)

                return redirect('dashboard')
            else:
                # This triggers if the PIN is wrong or user doesn't exist
                messages.error(request, "Invalid phone number or PIN.")
        else:
            messages.error(request, "Please correct the errors below.")
    else:
        form = UserLoginForm()

    return render(request, 'auth/login.html', {'login_form': form})


def logout_view(request):
    """
    Terminates session and redirects to home.
    """
    logout(request)
    messages.info(request, "You have been securely logged out.")
    return redirect('home')


# ==============================================================================
# PRIVACY & ACCOUNT MANAGEMENT
# ==============================================================================

@login_required
@require_POST  # Security: Ensures this can only be triggered via a form submission (POST)
def toggle_privacy(request):
    """
    Panic Button / Stealth Mode:
    Toggles the user's is_public field.
    """
    user = request.user

    # Flip the switch
    user.is_public = not user.is_public
    user.save()

    if user.is_public:
        messages.success(request, "Privacy Updated: You are now VISIBLE to the network.")
    else:
        messages.warning(request, "Privacy Updated: You are now HIDDEN (Stealth Mode).")

    # Redirect back to exactly where they clicked the button (Dashboard, Settings, etc.)
    # Fallback to '/' if HTTP_REFERER is missing
    return redirect(request.META.get('HTTP_REFERER', '/'))


@login_required
def deactivate_account(request):
    """
    Soft Delete / Account Departure:
    Sets is_active=False so they vanish without us losing database integrity.
    """
    if request.method == 'POST':
        user = request.user

        # Soft delete the user
        user.is_active = False
        user.save()

        # Log them out securely
        logout(request)

        # Inform them (this will show on the login/home page they are redirected to)
        messages.info(request, "Your account has been deactivated and removed from the public platform.")

        # Note: Change 'account_login' if your login URL name is just 'login'
        return redirect('login')

        # If it's a GET request, show them the "Are you sure?" warning page
    return render(request, 'accounts/deactivate_confirm.html')