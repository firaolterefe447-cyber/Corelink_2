from django.shortcuts import render, redirect
from django.contrib.auth import authenticate, login, logout
from django.contrib.auth.decorators import login_required
from django.views.decorators.http import require_http_methods
from django.contrib import messages

# IMPORT FORMS
from .forms import (
    UserLoginForm,
    ExpertApplicationForm,
    VisionaryApplicationForm,
    FounderApplicationForm,
    CommunityContributorForm
)

# ==========================================
# ONBOARDING CONTROLLERS (The Application Flow)
# ==========================================

def join_gate_view(request):
    """
    Entry point for the CoreLink ecosystem.
    Points to the template in theme/templates/auth/
    """
    return render(request, 'auth/join_gate.html')


def application_success_view(request):
    """
    The 'Waiting Room' page.
    Users are redirected here after submitting their application.
    """
    return render(request, 'auth/application_success.html')


def apply_expert_view(request):
    if request.method == 'POST':
        # Note: request.FILES is required because Experts upload a CV
        form = ExpertApplicationForm(request.POST, request.FILES)
        if form.is_valid():
            form.save()
            messages.success(request, "Application Received! We will review your CV shortly.")
            return redirect('application_success')
        else:
            messages.error(request, "Please correct the errors below.")
    else:
        form = ExpertApplicationForm()

    return render(request, 'auth/apply_expert.html', {'form': form})


def apply_visionary_view(request):
    if request.method == 'POST':
        form = VisionaryApplicationForm(request.POST)
        if form.is_valid():
            form.save()
            messages.success(request, "Vision Statement Received. Welcome to the queue.")
            return redirect('application_success')
        else:
            messages.error(request, "Please correct the errors below.")
    else:
        form = VisionaryApplicationForm()

    return render(request, 'auth/apply_visionary.html', {'form': form})


def apply_founder_view(request):
    if request.method == 'POST':
        form = FounderApplicationForm(request.POST)
        if form.is_valid():
            form.save()
            messages.success(request, "Company Profile Received. We will review your pitch.")
            return redirect('application_success')
        else:
            messages.error(request, "Please correct the errors below.")
    else:
        form = FounderApplicationForm()

    return render(request, 'auth/apply_founder.html', {'form': form})


def apply_contributor_view(request):
    if request.method == 'POST':
        form = CommunityContributorForm(request.POST)
        if form.is_valid():
            form.save()
            messages.success(request, "Thank you for volunteering! We will contact you on Telegram.")
            return redirect('home')  # Redirect to home since they don't have an account
    else:
        form = CommunityContributorForm()

    return render(request, 'auth/apply_contributor.html', {'form': form})


# ==========================================
# AUTHENTICATION CONTROLLERS
# ==========================================

@require_http_methods(["GET", "POST"])
def login_view(request):
    """
    Secure Login Handler using Phone Number.
    Automatically handles 09..., 07..., 9..., +251 inputs via the Form logic.
    """
    # 1. If user is already logged in, send to dashboard
    if request.user.is_authenticated:
        return redirect('dashboard')

    if request.method == 'POST':
        form = UserLoginForm(request.POST)

        # 2. Validate Form (This runs clean_phone_number automatically)
        if form.is_valid():
            # Get the ALREADY cleaned +251 number from the form
            phone = form.cleaned_data['phone_number']
            password = form.cleaned_data['password']

            # 3. Authenticate using the cleaned number
            user = authenticate(request, username=phone, password=password)

            if user is not None:
                # A. Check Active Status
                if not user.is_active:
                    messages.error(request, "This account has been deactivated.")
                    return render(request, 'auth/login.html', {'form': form})

                # B. Check Verification (Optional based on your logic)
                if not user.is_verified and not user.is_staff and not user.is_superuser:
                    messages.error(request, "Your account is pending Admin approval.")
                    return render(request, 'auth/login.html', {'form': form})

                # C. Success
                login(request, user)
                next_url = request.GET.get('next', 'dashboard')
                return redirect(next_url)
            else:
                # D. Failed Authentication
                messages.error(request, "Invalid phone number or password.")
        else:
            # Form validation failed (e.g., bad phone format)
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