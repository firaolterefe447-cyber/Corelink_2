from django import forms
from django.core.exceptions import ValidationError
from django.db import transaction
from django.utils.translation import gettext_lazy as _
import urllib.parse

# --- MODEL IMPORTS ---
from .models import (
    CustomUser,
    UniversalSocialLink,
    UniversalContactMethod,
    ApplicationRequest,
    CommunityContributor
)

# --- PROFILE IMPORTS ---
from profiles.models import (
    ExpertProfile, ExpertHeadline, ExpertSkill,
    VisionaryProfile, VisionBlock, LearningTarget,
    FounderProfile
)


# ==========================================
# 0. TAILWIND STYLING MIXIN
# ==========================================
class TailwindFormMixin:
    """
    Supercharged Mixin: Adds Icons, Hover Effects, and Pro Typography.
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

        # Loop through fields and inject styles
        for field_name, field in self.fields.items():
            css_class = (
                "w-full bg-slate-50 border border-slate-200 rounded-xl "
                "text-sm font-bold text-slate-800 placeholder-slate-400 "
                "focus:bg-white focus:border-emerald-500 focus:ring-4 focus:ring-emerald-500/10 "
                "outline-none transition-all duration-200 ease-in-out "
                "shadow-sm hover:border-slate-300"
            )

            if isinstance(field.widget, forms.EmailInput) or 'email' in field_name:
                css_class += f" pl-11 py-3 bg-[url('data:image/svg+xml,{ICONS['mail']}')] bg-no-repeat bg-[left_1rem_center] bg-[length:1.2rem]"
            elif isinstance(field.widget, forms.URLInput) or 'url' in field_name or 'link' in field_name:
                css_class += f" pl-11 py-3 bg-[url('data:image/svg+xml,{ICONS['link']}')] bg-no-repeat bg-[left_1rem_center] bg-[length:1.2rem]"
            elif isinstance(field.widget, forms.DateInput) or 'date' in field_name:
                css_class += f" pl-11 py-3 bg-[url('data:image/svg+xml,{ICONS['calendar']}')] bg-no-repeat bg-[left_1rem_center] bg-[length:1.2rem]"
            elif isinstance(field.widget, forms.PasswordInput):
                css_class += f" pl-11 py-3 bg-[url('data:image/svg+xml,{ICONS['lock']}')] bg-no-repeat bg-[left_1rem_center] bg-[length:1.2rem]"
            elif isinstance(field.widget, forms.Select):
                css_class += f" px-4 py-3 appearance-none bg-[url('data:image/svg+xml,{ICONS['chevron']}')] bg-no-repeat bg-[right_1rem_center] bg-[length:1.2rem] cursor-pointer"
            elif isinstance(field.widget, forms.CheckboxInput):
                css_class = "w-5 h-5 text-emerald-600 bg-slate-100 border-slate-300 rounded focus:ring-emerald-500 focus:ring-offset-0 cursor-pointer"
            elif isinstance(field.widget, forms.Textarea):
                css_class += " px-4 py-3 h-32 resize-none leading-relaxed"
            else:
                css_class += " px-4 py-3"

            existing_classes = field.widget.attrs.get('class', '')
            field.widget.attrs['class'] = f"{existing_classes} {css_class}".strip()


# ==========================================
# 1. AUTHENTICATION FORMS
# ==========================================

class UserLoginForm(TailwindFormMixin, forms.Form):
    """
    Custom Login Form for Phone Number Authentication.
    """
    phone_number = forms.CharField(
        label=_("Phone Number"),
        widget=forms.TextInput(attrs={'placeholder': 'e.g. 09... or 07...', 'autofocus': 'true'})
    )
    password = forms.CharField(
        label=_("Password"),
        widget=forms.PasswordInput(attrs={'placeholder': '••••••••'})
    )

    def clean_phone_number(self):
        """
        Normalize phone number for Login.
        Accepts: 09, 07, 9, 7, +251, 251
        Returns: +251...
        """
        phone = self.cleaned_data.get('phone_number', '').strip()

        # 1. Remove spaces and dashes
        phone = phone.replace(" ", "").replace("-", "")

        # 2. Logic: Handle Local Format (Starts with '0')
        # This covers '09' (Ethio) and '07' (Safaricom)
        if phone.startswith('0') and len(phone) == 10:
            phone = f"+251{phone[1:]}"

        # 3. Logic: Handle Short Format (Length 9)
        # This covers '9...' and '7...'
        elif len(phone) == 9:
            phone = f"+251{phone}"

        # 4. Logic: Handle International without Plus (Starts with '251')
        elif phone.startswith('251') and len(phone) == 12:
            phone = f"+{phone}"

        # 5. Final Validation (No Uniqueness Check for Login)
        if not phone.startswith('+251') or len(phone) != 13:
            raise ValidationError("Invalid Format. Please use 09..., 07... or +251...")

        return phone


# ==========================================
# 2. IDENTITY MANAGEMENT FORMS (Dashboard)
# ==========================================

class UniversalSocialLinkForm(TailwindFormMixin, forms.ModelForm):
    class Meta:
        model = UniversalSocialLink
        fields = ['platform_name', 'url']
        widgets = {
            'platform_name': forms.TextInput(attrs={'placeholder': 'e.g. LinkedIn, GitHub, Behance'}),
            'url': forms.URLInput(attrs={'placeholder': 'https://...'}),
        }


class UniversalContactMethodForm(TailwindFormMixin, forms.ModelForm):
    class Meta:
        model = UniversalContactMethod
        fields = ['type', 'value']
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
    """
    The Foundation: Handles the Account Creation (CustomUser) for all roles.
    Sets is_verified = False to lock them out until approval.
    """
    password = forms.CharField(
        widget=forms.PasswordInput(attrs={'placeholder': '••••••••'}),
        label="Password"
    )
    confirm_password = forms.CharField(
        widget=forms.PasswordInput(attrs={'placeholder': '••••••••'}),
        label="Confirm Password"
    )

    telegram_handle = forms.CharField(
        label="Telegram Username",
        widget=forms.TextInput(attrs={'placeholder': '@username'})
    )
    current_location = forms.CharField(
        label="Current City",
        widget=forms.TextInput(attrs={'placeholder': 'e.g. Addis Ababa'})
    )
    phone_number = forms.CharField(
        label="Phone Number",
        widget=forms.TextInput(attrs={'placeholder': '09... or 07...'})
    )

    class Meta:
        model = CustomUser
        fields = ['full_name', 'phone_number', 'telegram_handle', 'current_location']
        widgets = {
            'full_name': forms.TextInput(attrs={'placeholder': 'Full Legal Name'}),
        }

    def clean_phone_number(self):
        """
        Normalize phone number for Registration.
        Strictly checks if number is already taken.
        """
        phone = self.cleaned_data.get('phone_number', '').strip()

        # 1. Remove spaces and dashes
        phone = phone.replace(" ", "").replace("-", "")

        # 2. Logic: Handle Local Format (Starts with '0')
        # This covers '09' (Ethio) and '07' (Safaricom)
        if phone.startswith('0') and len(phone) == 10:
            phone = f"+251{phone[1:]}"

        # 3. Logic: Handle Short Format (Length 9)
        # This covers '9...' and '7...'
        elif len(phone) == 9:
            phone = f"+251{phone}"

        # 4. Logic: Handle International without Plus (Starts with '251')
        elif phone.startswith('251') and len(phone) == 12:
            phone = f"+{phone}"

        # 5. Final Validation
        if not phone.startswith('+251') or len(phone) != 13:
            raise ValidationError("Invalid Format. Use 09..., 07..., or +251...")

        # 6. Check Uniqueness (Only for Registration)
        if CustomUser.objects.filter(phone_number=phone).exists():
            raise ValidationError("This phone number is already registered. Please login.")

        return phone

    def clean(self):
        """
        Cross-field validation for passwords.
        """
        cleaned_data = super().clean()
        password = cleaned_data.get("password")
        confirm_password = cleaned_data.get("confirm_password")

        if password and confirm_password and password != confirm_password:
            self.add_error('confirm_password', "Passwords do not match.")

        return cleaned_data

    def save_user(self, role_type):
        """
        Helper to create the User.
        CRITICAL: We pass 'role_type' so CustomUser.save() knows
        which ID Prefix to generate (EXP, VIS, FND).
        """
        user = super().save(commit=False)

        # 1. Set the Role explicitly BEFORE saving
        user.role = role_type

        # 2. Set Security defaults
        user.set_password(self.cleaned_data['password'])
        user.is_verified = False  # THE LOCK: Admin must approve later
        user.is_active = True  # Active in DB, but verified=False blocks dashboard

        # 3. SAVE (Triggers generate_corelink_id in models.py using the role set above)
        user.save()
        return user


# --- ROLE A: EXPERT FORM ---
class ExpertApplicationForm(BaseRegistrationForm):
    current_role = forms.CharField(
        label="Current Professional Role",
        widget=forms.TextInput(attrs={'placeholder': 'e.g. Senior Backend Developer'})
    )
    key_skills = forms.CharField(
        label="Key Skills",
        widget=forms.TextInput(attrs={'placeholder': 'e.g. Python, Django, System Architecture'})
    )
    professional_narrative = forms.CharField(
        widget=forms.Textarea(attrs={'rows': 4, 'placeholder': 'Describe your career journey and mastery...'}),
        label="Professional Narrative"
    )
    why_corelink = forms.CharField(
        widget=forms.Textarea(
            attrs={'rows': 3, 'placeholder': 'Are you looking to mentor, join a startup, or consult?'}),
        label="Why CoreLink? (Private)"
    )
    cv_file = forms.FileField(label="Upload CV (PDF)", required=True)

    def save(self, commit=True):
        with transaction.atomic():
            # 1. Create User (Generates EXP-26-XXXX ID)
            user = self.save_user(role_type=CustomUser.Role.EXPERT)

            # 2. Create PUBLIC Profile (Saved Immediately to DB)
            profile = ExpertProfile.objects.create(
                user=user,
                location=self.cleaned_data['current_location'],
                bio_narrative=self.cleaned_data['professional_narrative'],
                cv_file=self.cleaned_data['cv_file'],
                years_experience=1
            )

            # 3. Create Specifics (Headline & Skills)
            ExpertHeadline.objects.create(
                profile=profile, title=self.cleaned_data['current_role'], is_primary=True
            )

            if self.cleaned_data['key_skills']:
                for skill in self.cleaned_data['key_skills'].split(','):
                    ExpertSkill.objects.create(
                        profile=profile, name=skill.strip(), level='SENIOR', admin_status='PENDING'
                    )

            # 4. PREPARE FULL SNAPSHOT (User Data + Form Data)
            # This ensures EVERY piece of info (name, phone, role, bio) is in the JSON
            snapshot_data = {
                # --- User Identity ---
                "full_name": user.full_name,
                "phone_number": user.phone_number,
                "telegram_handle": user.telegram_handle,
                "location": user.current_location,
                # --- Expert Specifics ---
                "current_role": self.cleaned_data['current_role'],
                "key_skills": self.cleaned_data['key_skills'],
                "professional_narrative": self.cleaned_data['professional_narrative'],
                "why_corelink": self.cleaned_data['why_corelink'],  # Private Field
                "cv_filename": self.cleaned_data['cv_file'].name
            }

            # 5. Create Application Request (With Full Snapshot)
            ApplicationRequest.objects.create(
                user=user,
                role_type=ApplicationRequest.RoleType.EXPERT,
                cv_file=self.cleaned_data['cv_file'],
                submission_data=snapshot_data  # <--- FULL DATA HERE
            )
            return user


# --- ROLE B: VISIONARY FORM ---
class VisionaryApplicationForm(BaseRegistrationForm):
    institution = forms.CharField(
        label="Current Institution",
        widget=forms.TextInput(attrs={'placeholder': 'University, College, or Self-Taught'})
    )
    field_of_interest = forms.CharField(
        label="Field of Interest",
        widget=forms.TextInput(attrs={'placeholder': 'e.g. Architecture, CS, Economics'})
    )
    current_status = forms.CharField(
        label="Current Status",
        widget=forms.TextInput(attrs={'placeholder': 'e.g. 3rd Year Student'})
    )
    journey_narrative = forms.CharField(
        widget=forms.Textarea(attrs={'rows': 4, 'placeholder': 'Tell us about your learning journey and habits...'}),
        label="Deep-Self Narrative"
    )
    vision_2030 = forms.CharField(
        widget=forms.Textarea(
            attrs={'rows': 6, 'placeholder': 'Where do you see yourself in 2030? What problem are you solving?'}),
        label="The 2030 Vision",
        min_length=200,
        help_text="Minimum 200 characters."
    )

    def save(self, commit=True):
        with transaction.atomic():
            # 1. Create User
            user = self.save_user(role_type=CustomUser.Role.VISIONARY)

            # 2. Create Public Profile
            profile = VisionaryProfile.objects.create(
                user=user,
                institution=self.cleaned_data['institution'],
                current_title=self.cleaned_data['current_status'],
                location=self.cleaned_data['current_location'],
                bio_narrative=self.cleaned_data['journey_narrative']
            )

            # 3. Create Vision Block & Target
            VisionBlock.objects.create(
                profile=profile, title="My 2030 Vision",
                content=self.cleaned_data['vision_2030'], order=1
            )
            LearningTarget.objects.create(
                profile=profile, skill_name=self.cleaned_data['field_of_interest'],
                learning_motivation="Primary Application Interest", status='INTERESTED'
            )

            # 4. PREPARE FULL SNAPSHOT
            snapshot_data = {
                # --- User Identity ---
                "full_name": user.full_name,
                "phone_number": user.phone_number,
                "telegram_handle": user.telegram_handle,
                "location": user.current_location,
                # --- Visionary Specifics ---
                "institution": self.cleaned_data['institution'],
                "field_of_interest": self.cleaned_data['field_of_interest'],
                "current_status": self.cleaned_data['current_status'],
                "journey_narrative": self.cleaned_data['journey_narrative'],
                "vision_2030": self.cleaned_data['vision_2030']
            }

            # 5. Create Request
            ApplicationRequest.objects.create(
                user=user,
                role_type=ApplicationRequest.RoleType.VISIONARY,
                submission_data=snapshot_data  # <--- FULL DATA HERE
            )
            return user


# --- ROLE C: FOUNDER FORM ---
# --- ROLE C: FOUNDER FORM ---
class FounderApplicationForm(BaseRegistrationForm):
    FOUNDER_ROLES = [
        ('FOUNDER', 'Founder'),
        ('CO_FOUNDER', 'Co-Founder'),
        ('CEO', 'CEO'),
        ('GM', 'General Manager')
    ]

    founder_role = forms.ChoiceField(choices=FOUNDER_ROLES, label="Your Role")
    company_name = forms.CharField(label="Company / Project Name")
    company_location = forms.CharField(label="Company Location")
    industry = forms.CharField(label="Industry")

    website = forms.CharField(
        label="Website / Social Link",
        required=False,
        widget=forms.TextInput(attrs={'placeholder': 'e.g. www.company.com'})
    )

    reason_for_joining = forms.CharField(
        widget=forms.Textarea(attrs={'rows': 4}),
        label="CoreLink Intent"
    )

    def clean_website(self):
        url = self.cleaned_data.get('website')
        if url and not url.startswith(('http://', 'https://')):
            url = 'https://' + url
        return url

    def save(self, commit=True):
        with transaction.atomic():
            # 1. Create User (Standard BaseRegistrationForm logic)
            user = self.save_user(role_type=CustomUser.Role.FOUNDER)

            # --- FIX: Get human-readable role label manually ---
            # We convert the choices list to a dict to look up the display name
            raw_role_value = self.cleaned_data.get('founder_role')
            role_display_name = dict(self.FOUNDER_ROLES).get(raw_role_value, raw_role_value)

            # 2. Create Public Profile
            FounderProfile.objects.create(
                user=user,
                company_name=self.cleaned_data['company_name'],
                founder_name=user.full_name,
                sector=self.cleaned_data['industry'],
                location=self.cleaned_data['company_location'],
                # Fixed: Using role_display_name instead of self.get_founder_role_display()
                mission_stmt=f"Role: {role_display_name}"
            )

            # 3. Create Social Link
            if self.cleaned_data.get('website'):
                UniversalSocialLink.objects.create(
                    user=user,
                    platform_name="Website",
                    url=self.cleaned_data['website'],
                    icon_slug="globe"
                )

            # 4. PREPARE FULL SNAPSHOT
            snapshot_data = {
                # --- User Identity ---
                "full_name": user.full_name,
                "phone_number": user.phone_number,
                "telegram_handle": user.telegram_handle,
                "location": user.current_location,
                # --- Founder Specifics ---
                "founder_role": role_display_name,  # Storing the readable label
                "company_name": self.cleaned_data['company_name'],
                "company_location": self.cleaned_data['company_location'],
                "industry": self.cleaned_data['industry'],
                "website": self.cleaned_data['website'],
                "reason_for_joining": self.cleaned_data['reason_for_joining']
            }

            # 5. Create Request
            ApplicationRequest.objects.create(
                user=user,
                role_type=ApplicationRequest.RoleType.FOUNDER,
                submission_data=snapshot_data
            )

            return user

# --- ROLE D: COMMUNITY CONTRIBUTOR FORM (Standalone) ---
class CommunityContributorForm(TailwindFormMixin, forms.ModelForm):
    """
    Simple form for volunteers. No User creation.
    """

    class Meta:
        model = CommunityContributor
        fields = ['full_name', 'telegram_username', 'contribution_area', 'message']
        widgets = {
            'full_name': forms.TextInput(attrs={'placeholder': 'Your Legal Name'}),
            'telegram_username': forms.TextInput(attrs={'placeholder': '@username'}),
            'contribution_area': forms.TextInput(attrs={'placeholder': 'e.g. Tech Support, Event Organizing'}),
            'message': forms.Textarea(attrs={'rows': 4, 'placeholder': 'Why do you want to help the hub?'}),
        }


# --- ADMIN FORMS ---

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