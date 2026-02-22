import logging
from django.shortcuts import render, redirect
from django.contrib.auth import authenticate, login, logout
from django.db import transaction, IntegrityError
from django.views.decorators.http import require_http_methods
from django.contrib import messages
from django.utils.http import url_has_allowed_host_and_scheme
from django.contrib.auth.forms import AuthenticationForm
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
@transaction.atomic
def apply_founder_view(request):
    if request.method == 'POST':
        form = FounderApplicationForm(request.POST)
        if form.is_valid():
            try:
                # The form.save() now handles User + Profile + Company + Membership
                user = form.save()

                # Success! The Snapshot is also created inside form.save()
                messages.success(request, "Application submitted! Your company and profile have been initialized.")
                return redirect('application_success')
            except Exception as e:
                # This will catch the 'AttributeError' if something
                # inside form.save() is still looking for old fields
                logger.error(f"Founder Application Critical Failure: {str(e)}")
                messages.error(request, f"Error: {str(e)}")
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
    Handles phone-based authentication.
    Verifies the Ethiopian phone format and 4-digit PIN against
    the verified status of the user profile.
    """
    if request.method == 'POST':
        form = UserLoginForm(request.POST)
        if form.is_valid():
            # Get normalized phone from the form's clean method
            phone_number = form.cleaned_data.get('phone_number')
            password = form.cleaned_data.get('password')

            # Django authenticate checks the USERNAME_FIELD (phone_number)
            user = authenticate(request, username=phone_number, password=password)

            if user is not None:
                # Admission review check
                if not user.is_verified:
                    messages.error(request,
                                   "your profile is under review our admisison team will reachout you soon for acceptce meesage then you can login")
                    return render(request, 'auth/login.html', {'login_form': form})

                login(request, user)
                messages.info(request, f"Welcome back, {user.full_name or phone_number}.")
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
    messages.info(request, "You have been logged out.")
    return redirect('home')