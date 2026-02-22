import logging
import uuid
from django import forms
from django.core.exceptions import ValidationError
from django.db import transaction
from django.utils.text import slugify
from django.utils.translation import gettext_lazy as _

# --- MODEL IMPORTS ---
from .models import (
    CustomUser,
    StaffUser,
    UniversalSocialLink,
    UniversalContactMethod,
    ApplicationRequest,
    CommunityContributor
)

# --- PROFILE IMPORTS ---
from profiles.models import (
    ExpertProfile,
    ExpertHeadline,
    VisionaryProfile,
    FounderProfile,
    Company,
    CompanyMember
)

logger = logging.getLogger(__name__)

# ==============================================================================
# 0. UI MIXINS & UTILITIES
# ==============================================================================

class StaffUserForm(forms.ModelForm):
    # Use a password widget so the characters are hidden while typing
    password = forms.CharField(widget=forms.PasswordInput(), required=False)

    class Meta:
        model = StaffUser
        fields = ('full_name', 'phone_number', 'password', 'is_active', 'is_staff', 'is_superuser', 'groups')

    def save(self, commit=True):
        user = super().save(commit=False)
        # Only set/update the password if the field is not empty
        if self.cleaned_data["password"]:
            user.set_password(self.cleaned_data["password"])
        if commit:
            user.save()
            self.save_m2m() # Required for the 'groups' field to save
        return user


class TailwindFormMixin:
    """
    Supercharged Mixin: Adds Icons, Hover Effects, and Pro Typography.
    Optimized for Tailwind CSS.
    """
    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)

        # --- ICON ASSETS (Encoded SVGs for CSS) ---
        ICONS = {
            'user': "%3Csvg xmlns='http://www.w3.org/2000/svg' fill='none' viewBox='0 0 24 24' stroke='%2394a3b8' stroke-width='2'%3E%3Cpath stroke-linecap='round' stroke-linejoin='round' d='M16 7a4 4 0 11-8 0 4 4 0 018 0zM12 14a7 7 0 00-7 7h14a7 7 0 00-7-7z' /%3E%3C/svg%3E",
            'mail': "%3Csvg xmlns='http://www.w3.org/2000/svg' fill='none' viewBox='0 0 24 24' stroke='%2394a3b8' stroke-width='2'%3E%3Cpath stroke-linecap='round' stroke-linejoin='round' d='M3 8l7.89 5.26a2 2 0 002.22 0L21 8M5 19h14a2 2 0 002-2V7a2 2 0 00-2-2H5a2 2 0 00-2-2H5a2 2 0 00-2 2v10a2 2 0 002 2z' /%3E%3C/svg%3E",
            'lock': "%3Csvg xmlns='http://www.w3.org/2000/svg' fill='none' viewBox='0 0 24 24' stroke='%2394a3b8' stroke-width='2'%3E%3Cpath stroke-linecap='round' stroke-linejoin='round' d='M12 15v2m-6 4h12a2 2 0 002-2v-6a2 2 0 00-2-2H6a2 2 0 00-2-2H6a2 2 0 00-2 2v6a2 2 0 002 2zm10-10V7a4 4 0 00-8 0v4h8z' /%3E%3C/svg%3E",
            'calendar': "%3Csvg xmlns='http://www.w3.org/2000/svg' fill='none' viewBox='0 0 24 24' stroke='%2394a3b8' stroke-width='2'%3E%3Cpath stroke-linecap='round' stroke-linejoin='round' d='M8 7V3m8 4V3m-9 8h10M5 21h14a2 2 0 002-2V7a2 2 0 00-2-2H5a2 2 0 00-2-2H5a2 2 0 00-2 2v12a2 2 0 002 2z' /%3E%3C/svg%3E",
            'link': "%3Csvg xmlns='http://www.w3.org/2000/svg' fill='none' viewBox='0 0 24 24' stroke='%2394a3b8' stroke-width='2'%3E%3Cpath stroke-linecap='round' stroke-linejoin='round' d='M13.828 10.172a4 4 0 00-5.656 0l-4 4a4 4 0 105.656 5.656l1.102-1.101m-.758-4.899a4 4 0 005.656 0l4-4a4 4 0 00-5.656-5.656l-1.1 1.1' /%3E%3C/svg%3E",
            'chevron': "%3Csvg xmlns='http://www.w3.org/2000/svg' fill='none' viewBox='0 0 24 24' stroke='%2394a3b8' stroke-width='2'%3E%3Cpath stroke-linecap='round' stroke-linejoin='round' d='M19 9l-7 7-7-7' /%3E%3C/svg%3E"
        }

        # Shared base classes
        base_classes = (
            "w-full bg-slate-50 border border-slate-200 rounded-xl "
            "text-sm font-bold text-slate-800 placeholder-slate-400 "
            "focus:bg-white focus:border-emerald-500 focus:ring-4 focus:ring-emerald-500/10 "
            "outline-none transition-all duration-200 ease-in-out "
            "shadow-sm hover:border-slate-300"
        )

        for field_name, field in self.fields.items():
            widget = field.widget
            extra_classes = " px-4 py-3"  # Default padding

            # Dynamic Icon Injection
            if isinstance(widget, forms.EmailInput) or 'email' in field_name:
                extra_classes = f" pl-11 py-3 bg-[url('data:image/svg+xml,{ICONS['mail']}')] bg-no-repeat bg-[left_1rem_center] bg-[length:1.2rem]"
            elif isinstance(widget, forms.URLInput) or 'url' in field_name or 'link' in field_name or 'website' in field_name:
                extra_classes = f" pl-11 py-3 bg-[url('data:image/svg+xml,{ICONS['link']}')] bg-no-repeat bg-[left_1rem_center] bg-[length:1.2rem]"
            elif isinstance(widget, forms.DateInput) or 'date' in field_name:
                extra_classes = f" pl-11 py-3 bg-[url('data:image/svg+xml,{ICONS['calendar']}')] bg-no-repeat bg-[left_1rem_center] bg-[length:1.2rem]"
            elif isinstance(widget, forms.PasswordInput):
                extra_classes = f" pl-11 py-3 bg-[url('data:image/svg+xml,{ICONS['lock']}')] bg-no-repeat bg-[left_1rem_center] bg-[length:1.2rem]"
            elif isinstance(widget, forms.Select):
                extra_classes = f" px-4 py-3 appearance-none bg-[url('data:image/svg+xml,{ICONS['chevron']}')] bg-no-repeat bg-[right_1rem_center] bg-[length:1.2rem] cursor-pointer"
            elif isinstance(widget, forms.CheckboxInput):
                base_classes = "w-5 h-5 text-emerald-600 bg-slate-100 border-slate-300 rounded focus:ring-emerald-500 focus:ring-offset-0 cursor-pointer"
                extra_classes = ""
            elif isinstance(widget, forms.Textarea):
                extra_classes = " px-4 py-3 h-32 resize-none leading-relaxed"

            # Merge and apply
            existing_classes = widget.attrs.get('class', '')
            widget.attrs['class'] = f"{existing_classes} {base_classes} {extra_classes}".strip()


def normalize_eth_phone(phone: str) -> str:
    """
    Centralized logic to clean Ethiopian phone numbers.
    Input: "0911...", "911...", "07...", "+2519..."
    Output: "+2519..."
    """
    if not phone:
        return ""

    phone = phone.replace(" ", "").replace("-", "").strip()

    if phone.startswith('0') and len(phone) == 10:
        return f"+251{phone[1:]}"
    elif len(phone) == 9:
        return f"+251{phone}"
    elif phone.startswith('251') and len(phone) == 12:
        return f"+{phone}"

    return phone


# ==============================================================================
# 1. AUTHENTICATION FORMS
# ==============================================================================

class UserLoginForm(TailwindFormMixin, forms.Form):
    """Custom Login Form for Phone Number Authentication."""
    phone_number = forms.CharField(
        label=_("Phone Number"),
        widget=forms.TextInput(attrs={'placeholder': 'e.g. 09... or 07...', 'autofocus': 'true'})
    )
    password = forms.CharField(
        label=_("Password"),
        widget=forms.PasswordInput(attrs={'placeholder': '••••••••'})
    )

    def clean_phone_number(self):
        phone = normalize_eth_phone(self.cleaned_data.get('phone_number', ''))
        if not phone.startswith('+251') or len(phone) != 13:
            raise ValidationError(_("Invalid Format. Please use 09..., 07... or +251..."))
        return phone


# ==============================================================================
# 2. IDENTITY MANAGEMENT FORMS (Dashboard)
# ==============================================================================

class UniversalSocialLinkForm(TailwindFormMixin, forms.ModelForm):
    class Meta:
        model = UniversalSocialLink
        fields = ['platform_name', 'url']
        help_texts = {
            'platform_name': 'The name of the platform where you are active.',
            'url': 'The web address (link) to your profile so others can connect with you.',
        }
        widgets = {
            'platform_name': forms.TextInput(attrs={'placeholder': 'e.g. LinkedIn, GitHub, Portfolio'}),
            'url': forms.URLInput(attrs={'placeholder': 'https://www.linkedin.com/in/yourprofile'}),
        }


class UniversalContactMethodForm(TailwindFormMixin, forms.ModelForm):
    class Meta:
        model = UniversalContactMethod
        fields = ['type', 'value']
        help_texts = {
            'type': 'The way people should reach out (e.g., Email, Phone, or Telegram).',
            'value': 'Your contact handle or address (e.g., your@email.com).',
        }
        widgets = {
            'type': forms.TextInput(attrs={'placeholder': 'e.g. Email, Phone, Telegram'}),
            'value': forms.TextInput(attrs={'placeholder': 'Enter the contact details...'}),
        }


class AvatarUpdateForm(TailwindFormMixin, forms.ModelForm):
    class Meta:
        model = CustomUser
        fields = ['avatar']
        widgets = {
            'avatar': forms.FileInput()
        }


# ==============================================================================
# 3. ONBOARDING APPLICATION FORMS (The Airlock)
# ==============================================================================

class BaseRegistrationForm(TailwindFormMixin, forms.ModelForm):
    """The Foundation: Handles the Account Creation (CustomUser) for all roles."""
    password = forms.CharField(
        widget=forms.PasswordInput(attrs={'placeholder': '4 digit PIN '}),
        label=_("Password")
    )
    confirm_password = forms.CharField(
        widget=forms.PasswordInput(attrs={'placeholder': '••••••••'}),
        label=_("Confirm Password")
    )
    telegram_handle = forms.CharField(
        label=_("Telegram Username"),
        widget=forms.TextInput(attrs={'placeholder': '@username'})
    )
    current_location = forms.CharField(
        label=_("Current City"),
        widget=forms.TextInput(attrs={'placeholder': 'e.g. Addis Ababa'})
    )
    phone_number = forms.CharField(
        label=_("Phone Number"),
        widget=forms.TextInput(attrs={'placeholder': '09... or 07...'})
    )

    class Meta:
        model = CustomUser
        fields = ['full_name', 'phone_number', 'telegram_handle', 'current_location']
        widgets = {
            'full_name': forms.TextInput(attrs={'placeholder': 'Full Name'}),
        }

    def clean_phone_number(self):
        phone = normalize_eth_phone(self.cleaned_data.get('phone_number', ''))
        if not phone.startswith('+251') or len(phone) != 13:
            raise ValidationError(_("Invalid Format. Use 09..., 07..., or +251..."))
        if CustomUser.objects.filter(phone_number=phone).exists():
            raise ValidationError(_("This phone number is already registered. Please login."))
        return phone

    def clean(self):
        cleaned_data = super().clean()
        password = cleaned_data.get("password")
        confirm_password = cleaned_data.get("confirm_password")
        if password and confirm_password and password != confirm_password:
            self.add_error('confirm_password', _("Passwords do not match."))
        return cleaned_data

    def save_user(self, role_type):
        user = super().save(commit=False)
        user.role = role_type
        user.set_password(self.cleaned_data['password'])
        user.is_verified = False
        user.is_active = True
        user.save()
        return user


# --- ROLE A: EXPERT FORM ---
class ExpertApplicationForm(BaseRegistrationForm):
    current_role = forms.CharField(
        label=_("Current Professional Role/Title"),
        widget=forms.TextInput(attrs={'placeholder': 'e.g. Senior Backend Developer, Medical Doctor'})
    )
    key_skills = forms.CharField(
        label=_("Key Skills"),
        widget=forms.TextInput(attrs={'placeholder': 'e.g. Web Development, Communication, Marketing'})
    )
    professional_narrative = forms.CharField(
        widget=forms.Textarea(attrs={'rows': 4, 'placeholder': 'Describe your career journey and mastery...'}),
        label=_("Professional Narrative")
    )
    why_corelink = forms.CharField(
        widget=forms.Textarea(
            attrs={'rows': 3, 'placeholder': 'Why do you want to join our community? What do you expect?'}),
        label=_("Why CoreLink? (Private)")
    )
    cv_file = forms.FileField(label=_("Upload CV (PDF)"), required=False)

    def save(self, commit=True):
        with transaction.atomic():
            user = self.save_user(role_type=CustomUser.Role.EXPERT)

            if self.cleaned_data.get('phone_number'):
                UniversalContactMethod.objects.create(
                    user=user, type="Phone", value=self.cleaned_data['phone_number']
                )

            if self.cleaned_data.get('telegram_handle'):
                UniversalContactMethod.objects.create(
                    user=user, type="Telegram", value=self.cleaned_data['telegram_handle']
                )

            uploaded_cv = self.cleaned_data.get('cv_file')
            cv_filename_str = uploaded_cv.name if uploaded_cv else "No CV Uploaded"

            profile = ExpertProfile.objects.create(
                user=user,
                location=self.cleaned_data['current_location'],
                bio_narrative=self.cleaned_data['professional_narrative'],
                cv_file=uploaded_cv,
                years_experience=1
            )

            ExpertHeadline.objects.create(
                profile=profile, title=self.cleaned_data['current_role'], is_primary=True
            )

            snapshot_data = {
                "full_name": user.full_name,
                "phone_number": user.phone_number,
                "telegram_handle": user.telegram_handle,
                "location": user.current_location,
                "current_role": self.cleaned_data['current_role'],
                "key_skills": self.cleaned_data['key_skills'],
                "professional_narrative": self.cleaned_data['professional_narrative'],
                "why_corelink": self.cleaned_data['why_corelink'],
                "cv_filename": cv_filename_str
            }

            ApplicationRequest.objects.create(
                user=user,
                role_type=CustomUser.Role.EXPERT,
                submission_data=snapshot_data
            )
            return user


# --- ROLE B: VISIONARY FORM ---
class VisionaryApplicationForm(BaseRegistrationForm):
    institution = forms.CharField(
        label=_("Current Institution/school"),
        widget=forms.TextInput(attrs={'placeholder': 'Addis Ababa University ,AASTU ,Self-Taught,College...'})
    )
    field_of_interest = forms.CharField(
        label=_("Field of Interest/Study"),
        widget=forms.TextInput(attrs={'placeholder': 'e.g. Computer science, Medicine, Economics, Law'})
    )
    current_status = forms.CharField(
        label=_("Current Status"),
        widget=forms.TextInput(attrs={'placeholder': 'e.g. 3rd year Computer Science student'})
    )
    journey_narrative = forms.CharField(
        widget=forms.Textarea(attrs={'rows': 4, 'placeholder': ''}),
        label=_("Explain Yourself")
    )

    def save(self, commit=True):
        with transaction.atomic():
            user = self.save_user(role_type=CustomUser.Role.VISIONARY)

            profile = VisionaryProfile.objects.create(
                user=user,
                institution=self.cleaned_data['institution'],
                current_title=self.cleaned_data['current_status'],
                location=self.cleaned_data['current_location'],
                bio_narrative=self.cleaned_data['journey_narrative'],
                field_of_interest=self.cleaned_data['field_of_interest']
            )

            if self.cleaned_data.get('phone_number'):
                UniversalContactMethod.objects.create(
                    user=user, type="Phone", value=self.cleaned_data['phone_number']
                )

            if self.cleaned_data.get('telegram_handle'):
                UniversalContactMethod.objects.create(
                    user=user, type="Telegram", value=self.cleaned_data['telegram_handle']
                )

            snapshot_data = {
                "full_name": user.full_name,
                "phone_number": user.phone_number,
                "telegram_handle": user.telegram_handle,
                "location": user.current_location,
                "institution": self.cleaned_data['institution'],
                "field_of_interest": self.cleaned_data['field_of_interest'],
                "current_status": self.cleaned_data['current_status'],
                "journey_narrative": self.cleaned_data['journey_narrative']
            }

            ApplicationRequest.objects.create(
                user=user,
                role_type=ApplicationRequest.RoleType.VISIONARY,
                submission_data=snapshot_data
            )

            return user


# --- ROLE C: FOUNDER FORM (WITH INSTANT SLUGS & INDEPENDENT COMPANY) ---
import uuid
from django import forms
from django.db import transaction
from django.utils.text import slugify
from django.utils.translation import gettext_lazy as _
from django.utils import timezone


# Adjust these imports based on your actual app structure
# from accounts.models import CustomUser, FounderProfile
# from companies.models import Company, CompanyMember
# from registration.models import ApplicationRequest
# from .base_forms import BaseRegistrationForm

class FounderApplicationForm(BaseRegistrationForm):
    # 1. ROLE (Free Text)
    founder_role = forms.CharField(
        max_length=100,
        label=_("Your Role"),
        widget=forms.TextInput(attrs={'placeholder': _('e.g. CEO, Founder, Managing Director')})
    )

    # 2. ORGANIZATION DETAILS
    company_name = forms.CharField(max_length=200, label=_("Company Name"))
    company_location = forms.CharField(max_length=100, label=_("Office Location"))
    sector = forms.CharField(max_length=100, label=_("Industry/Sector"))
    website = forms.CharField(
        label=_("Website / Social Link"),
        required=False,
        widget=forms.TextInput(attrs={'placeholder': 'https://...'})
    )

    # 3. THE MISSION
    mission_stmt = forms.CharField(
        widget=forms.Textarea(attrs={'rows': 4}),
        label=_("Company Mission")
    )

    def clean_website(self):
        """Ensures all websites have proper HTTP/HTTPS protocols."""
        url = self.cleaned_data.get('website')
        if url and not url.startswith(('http://', 'https://')):
            url = 'https://' + url
        return url

    def save(self, commit=True):
        # We use atomic to ensure if any step fails, the whole process rolls back
        # No orphan users or half-created companies!
        with transaction.atomic():
            # A. CREATE THE USER
            # (Assuming save_user is a method from your BaseRegistrationForm)
            user = self.save_user(role_type='FOUNDER')  # Update role_type reference if needed

            # B. SYNC IDENTITY FIELDS
            user.telegram_handle = self.cleaned_data.get('telegram_handle')
            user.current_location = self.cleaned_data.get('current_location')
            user.save()

            # C. GENERATE INSTANT UNIQUE SLUGS
            base_company_slug = slugify(self.cleaned_data['company_name']) or "company"
            unique_company_slug = f"{base_company_slug}-{uuid.uuid4().hex[:6]}"
            unique_personal_slug = f"founder-{uuid.uuid4().hex[:6]}"

            # D. CREATE THE PERSONAL PROFILE
            FounderProfile.objects.create(
                user=user,
                slug=unique_personal_slug
            )

            # E. CREATE THE INDEPENDENT COMPANY
            company = Company.objects.create(
                slug=unique_company_slug,
                name=self.cleaned_data['company_name'],
                sector=self.cleaned_data['sector'],
                location=self.cleaned_data['company_location'],
                mission_stmt=self.cleaned_data['mission_stmt']
            )

            # F. LINK THE FOUNDER AS THE OWNER OF THE COMPANY
            CompanyMember.objects.create(
                company=company,
                user=user,
                role='OWNER',  # Connects safely to CompanyMember.Role.OWNER
                job_title=self.cleaned_data['founder_role'],
                is_active=True
            )

            # G. CAPTURE EVERYTHING IN SNAPSHOT FOR ADMIN REVIEW
            snapshot_data = {
                "full_name": user.full_name,
                "phone_number": str(user.phone_number),
                "telegram_handle": user.telegram_handle,
                "personal_location": self.cleaned_data.get('current_location'),
                "founder_role": self.cleaned_data['founder_role'],
                "company_name": self.cleaned_data['company_name'],
                "company_location": self.cleaned_data['company_location'],
                "sector": self.cleaned_data['sector'],
                "website": self.cleaned_data.get('website'),
                "mission_statement": self.cleaned_data['mission_stmt'],
                "submitted_at": str(getattr(user, 'created_at', timezone.now()))
            }

            # H. SUBMIT THE REQUEST
            ApplicationRequest.objects.create(
                user=user,
                role_type='FOUNDER',  # Update role_type reference if needed
                submission_data=snapshot_data
            )

            return user
# ==============================================================================
# 4. OTHER / ADMIN FORMS
# ==============================================================================

class CommunityContributorForm(TailwindFormMixin, forms.ModelForm):
    class Meta:
        model = CommunityContributor
        fields = ['full_name', 'telegram_username', 'contribution_area', 'message']
        widgets = {
            'full_name': forms.TextInput(attrs={'placeholder': 'Your Legal Name'}),
            'telegram_username': forms.TextInput(attrs={'placeholder': '@username'}),
            'contribution_area': forms.TextInput(attrs={'placeholder': 'e.g. Tech Support, Event Organizing'}),
            'message': forms.Textarea(attrs={'rows': 4, 'placeholder': 'Why do you want to help the hub?'}),
        }

class CustomUserAdminCreationForm(forms.ModelForm):
    password = forms.CharField(
        label=_("Password"),
        widget=forms.PasswordInput(attrs={'placeholder': '••••••••'}),
    )
    confirm_password = forms.CharField(
        label=_("Confirm Password"),
        widget=forms.PasswordInput(attrs={'placeholder': '••••••••'}),
    )

    class Meta:
        model = CustomUser
        fields = ("phone_number", "full_name", "role")

    def clean(self):
        cleaned_data = super().clean()
        password = cleaned_data.get("password")
        confirm_password = cleaned_data.get("confirm_password")
        if password != confirm_password:
            raise ValidationError(_("Passwords do not match."))
        return cleaned_data

    def save(self, commit=True):
        user = super().save(commit=False)
        user.set_password(self.cleaned_data["password"])
        if commit:
            user.save()
        return user