import logging
from django import forms
from django.utils.translation import gettext_lazy as _

from .models import (
    BusinessChallenge,
    CompanyNeed,
    Team,
    TeamMembership,
    PreferenceApplication,
    ConnectionRequest
)

logger = logging.getLogger(__name__)

# ==============================================================================
# TAILWIND MIXIN
# ==============================================================================

class TailwindFormMixin:
    INPUT_CSS = "w-full px-4 py-2.5 bg-slate-50 border border-slate-200 rounded-lg focus:bg-white focus:ring-2 focus:ring-slate-900 focus:border-transparent outline-none transition-all text-sm font-semibold text-slate-800 placeholder-slate-400"
    TEXTAREA_CSS = "w-full px-4 py-3 bg-slate-50 border border-slate-200 rounded-lg focus:bg-white focus:ring-2 focus:ring-slate-900 focus:border-transparent outline-none transition-all text-sm text-slate-600 leading-relaxed resize-none"
    SELECT_CSS = "w-full px-4 py-2.5 bg-slate-50 border border-slate-200 rounded-lg focus:bg-white focus:ring-2 focus:ring-slate-900 outline-none text-sm font-bold text-slate-700 cursor-pointer"
    CHECKBOX_CSS = "w-4 h-4 text-slate-900 border-slate-300 rounded focus:ring-slate-900 cursor-pointer"

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        for field_name, field in self.fields.items():
            widget = field.widget
            if isinstance(widget, (forms.TextInput, forms.URLInput, forms.EmailInput, forms.NumberInput, forms.PasswordInput)):
                widget.attrs.update({'class': self.INPUT_CSS})
            elif isinstance(widget, forms.Textarea):
                widget.attrs.update({'class': self.TEXTAREA_CSS})
            elif isinstance(widget, (forms.Select, forms.SelectMultiple)):
                widget.attrs.update({'class': self.SELECT_CSS})
            elif isinstance(widget, forms.CheckboxInput):
                widget.attrs.update({'class': self.CHECKBOX_CSS})
            elif isinstance(widget, (forms.DateInput, forms.DateTimeInput)):
                widget.attrs.update({'class': self.INPUT_CSS})

# ==============================================================================
# FORMS
# ==============================================================================

class BusinessChallengeForm(TailwindFormMixin, forms.ModelForm):
    class Meta:
        model = BusinessChallenge
        fields = ['title', 'description']
        widgets = {
            'title': forms.TextInput(attrs={'placeholder': 'What is your main technical blocker?'}),
            'description': forms.Textarea(attrs={'placeholder': 'Explain the context...', 'rows': 8}),
        }

class CompanyNeedForm(TailwindFormMixin, forms.ModelForm):
    class Meta:
        model = CompanyNeed
        # FIX: We now use the new text field 'required_skills' directly
        fields = ['title', 'category', 'arrangement', 'location', 'required_skills', 'description']
        widgets = {
            'title': forms.TextInput(attrs={'placeholder': 'e.g. Founding Engineer'}),
            'location': forms.TextInput(attrs={'placeholder': 'City, Country or Remote'}),
            'required_skills': forms.TextInput(attrs={'placeholder': 'Python, React, AWS (Comma separated)'}),
            'description': forms.Textarea(attrs={'rows': 5}),
        }
class PreferenceApplicationForm(TailwindFormMixin, forms.ModelForm):
    class Meta:
        model = PreferenceApplication
        fields = ['target_role_title', 'seeking', 'preferred_location', 'available_from', 'ideal_company_desc', 'min_pay_expectation', 'value_proposition']
        widgets = {
            'available_from': forms.DateInput(attrs={'type': 'date'}),
            'ideal_company_desc': forms.Textarea(attrs={'rows': 3}),
            'value_proposition': forms.Textarea(attrs={'rows': 4}),
        }

class ConnectionRequestForm(TailwindFormMixin, forms.ModelForm):
    class Meta:
        model = ConnectionRequest
        fields = ['title', 'description', 'target_people_description']
        widgets = {
            'description': forms.Textarea(attrs={'rows': 4}),
            'target_people_description': forms.Textarea(attrs={'rows': 4}),

        }


from django import forms
from .models import Team, JoinRequest

class TeamProposalForm(forms.ModelForm):
    class Meta:
        model = Team
        # We DO NOT include 'status' or 'leader' as those are set automatically
        fields = ['name', 'team_type', 'mission', 'roles_needed', 'telegram_link', 'is_recruiting']
        widgets = {
            'name': forms.TextInput(attrs={'class': 'w-full bg-gray-800 border border-gray-700 rounded-xl px-4 py-3 text-white placeholder-gray-500 focus:ring-2 focus:ring-blue-500', 'placeholder': 'e.g. Project Apollo'}),
            'team_type': forms.Select(attrs={'class': 'w-full bg-gray-800 border border-gray-700 rounded-xl px-4 py-3 text-white focus:ring-2 focus:ring-blue-500'}),
            'mission': forms.Textarea(attrs={'class': 'w-full bg-gray-800 border border-gray-700 rounded-xl px-4 py-3 text-white placeholder-gray-500 focus:ring-2 focus:ring-blue-500', 'rows': 4, 'placeholder': 'Describe the objective clearly...'}),
            'roles_needed': forms.Textarea(attrs={'class': 'w-full bg-gray-800 border border-gray-700 rounded-xl px-4 py-3 text-white placeholder-gray-500 focus:ring-2 focus:ring-blue-500', 'rows': 3, 'placeholder': '- 1 UI Designer\n- 2 Backend Devs'}),
            'telegram_link': forms.URLInput(attrs={'class': 'w-full bg-gray-800 border border-gray-700 rounded-xl px-4 py-3 text-white placeholder-gray-500 focus:ring-2 focus:ring-blue-500', 'placeholder': 'https://t.me/...'}),
            'is_recruiting': forms.CheckboxInput(attrs={'class': 'w-5 h-5 rounded border-gray-600 text-blue-600 focus:ring-blue-500 bg-gray-700'}),
        }

class JoinRequestForm(forms.ModelForm):
    class Meta:
        model = JoinRequest
        fields = ['narrative']
        widgets = {
            'narrative': forms.Textarea(attrs={'class': 'w-full bg-gray-800 border border-gray-700 rounded-xl px-4 py-3 text-white placeholder-gray-500 focus:ring-2 focus:ring-blue-500', 'rows': 3, 'placeholder': 'I have 3 years of React experience and I love this mission because...'}),
        }