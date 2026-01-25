from django import forms
from django.contrib.auth.forms import AuthenticationForm
from django.utils.translation import gettext_lazy as _
from .models import CustomUser, UniversalSocialLink, UniversalContactMethod


# --- TAILWIND MIXIN (Standardizes Look & Feel) ---
class TailwindFormMixin:
    """
    Applies consistent Tailwind styling to all account forms.
    """

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)

        # Style Definitions
        input_css = "w-full px-4 py-3 bg-slate-50 border border-slate-200 rounded-xl focus:bg-white focus:ring-2 focus:ring-emerald-500 focus:border-emerald-500 outline-none transition-all text-sm font-bold text-slate-900 placeholder-slate-400"
        select_css = "w-full px-4 py-3 bg-slate-50 border border-slate-200 rounded-xl focus:bg-white focus:ring-2 focus:ring-emerald-500 outline-none text-sm font-bold text-slate-700 cursor-pointer appearance-none"

        for field_name, field in self.fields.items():
            widget = field.widget
            if isinstance(widget, (forms.TextInput, forms.URLInput, forms.EmailInput, forms.PasswordInput)):
                widget.attrs['class'] = input_css
            elif isinstance(widget, forms.Select):
                widget.attrs['class'] = select_css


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
    class Meta:
        model = UniversalContactMethod
        fields = ['type', 'value']
        widgets = {
            'value': forms.TextInput(attrs={'placeholder': 'e.g. +251 911... or telegram_handle'}),
        }


class AvatarUpdateForm(forms.ModelForm):
    class Meta:
        model = CustomUser
        fields = ['avatar']