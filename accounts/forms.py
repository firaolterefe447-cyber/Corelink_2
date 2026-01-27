from django import forms
from django.contrib.auth.forms import AuthenticationForm
from django.utils.translation import gettext_lazy as _
from .models import CustomUser, UniversalSocialLink, UniversalContactMethod


# --- TAILWIND MIXIN (The "Make it Beautiful" Engine) ---
class TailwindFormMixin:
    """
    Inherit from this class to automatically style all fields
    with modern Tailwind CSS (Rounded corners, Emerald focus, Professional Typography).
    """

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)

        # 1. Loop through EVERY field in the form
        for field_name, field in self.fields.items():

            # Default Base Style (Applies to Text, URL, Email, Password, Number)
            # Smooth borders, Emerald focus ring, clean typography
            css_class = (
                "w-full px-4 py-3 bg-slate-50 border border-slate-200 rounded-xl "
                "focus:bg-white focus:ring-2 focus:ring-emerald-500 focus:border-emerald-500 "
                "outline-none transition-all text-sm font-bold text-slate-900 placeholder-slate-400"
            )

            # 2. Specific Logic for Special Widgets

            # SELECT DROP DOWNS (Removes default browser ugliness)
            if isinstance(field.widget, forms.Select):
                css_class += " cursor-pointer appearance-none bg-no-repeat bg-[right_1rem_center]"

            # TEXT AREAS (Taller, no horizontal resize)
            elif isinstance(field.widget, forms.Textarea):
                css_class += " h-32 resize-none align-top"

            # CHECKBOXES (Emerald tick, rounded corners)
            elif isinstance(field.widget, forms.CheckboxInput):
                css_class = "w-5 h-5 text-emerald-600 bg-slate-100 border-slate-300 rounded focus:ring-emerald-500 focus:ring-2"

            # FILE INPUTS (For Avatar Uploads - Styles the "Choose File" button)
            elif isinstance(field.widget, forms.FileInput):
                css_class = (
                    "block w-full text-sm text-slate-500 "
                    "file:mr-4 file:py-2.5 file:px-4 "
                    "file:rounded-full file:border-0 "
                    "file:text-sm file:font-bold "
                    "file:bg-emerald-50 file:text-emerald-700 "
                    "hover:file:bg-emerald-100 cursor-pointer"
                )

            # 3. INJECT THE CSS
            # preserves existing classes if you added some manually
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
        widget=forms.TextInput(attrs={'placeholder': 'e.g. +251 911...', 'autofocus': 'true'})
    )
    password = forms.CharField(
        label=_("Password"),
        widget=forms.PasswordInput(attrs={'placeholder': '••••••••'})
    )


# ==========================================
# 2. IDENTITY MANAGEMENT FORMS (Used in Dashboard)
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
    """
    Now using TailwindFormMixin instead of manual Meta styling.
    This keeps the styling consistent with the rest of the app.
    """

    class Meta:
        model = UniversalContactMethod
        fields = ['type', 'value']
        widgets = {
            'type': forms.TextInput(attrs={
                'placeholder': 'e.g. Email, Phone, Telegram'
            }),
            'value': forms.TextInput(attrs={
                'placeholder': 'Enter the contact details...'
            }),
        }


class AvatarUpdateForm(TailwindFormMixin, forms.ModelForm):
    """
    Form for updating profile picture.
    The Mixin will style the file input automatically.
    """

    class Meta:
        model = CustomUser
        fields = ['avatar']
        widgets = {
            'avatar': forms.FileInput()  # Mixin handles the CSS class
        }