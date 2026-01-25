from django.shortcuts import render, redirect
from django.contrib.auth import authenticate, login, logout
from django.contrib.auth.decorators import login_required
from django.views.decorators.http import require_http_methods
from django.contrib import messages
from .forms import UserLoginForm


# ==========================================
# AUTHENTICATION CONTROLLERS
# ==========================================

@require_http_methods(["GET", "POST"])

def login_view(request):
    """
    Secure Login Handler using Phone Number.
    Updated: Automatically prepends +251 to 9-digit input.
    """
    if request.user.is_authenticated:
        return redirect('dashboard')

    if request.method == 'POST':
        form = UserLoginForm(request.POST)
        if form.is_valid():
            # --- PHONE FORMATTING LOGIC ---
            phone_raw = form.cleaned_data.get('phone_number', '').strip()

            # If user types '911223344', convert to '+251911223344'
            if phone_raw.startswith('9') and len(phone_raw) == 9:
                phone = f"+251{phone_raw}"
            else:
                phone = phone_raw
            # ------------------------------

            password = form.cleaned_data.get('password')

            # Authenticate using the fully formatted '+251...' string
            user = authenticate(request, username=phone, password=password)

            if user is not None:
                if not user.is_active:
                    messages.error(request, "This account has been deactivated.")
                    return render(request, 'auth/login.html', {'form': form})

                if not user.is_verified and not user.is_staff and not user.is_superuser:
                    messages.error(request, "Your account is pending Admin approval.")
                    return render(request, 'auth/login.html', {'form': form})

                login(request, user)
                next_url = request.GET.get('next', 'dashboard')
                return redirect(next_url)
            else:
                messages.error(request, "Invalid phone number or password.")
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