import logging
from django import forms
from django.utils.translation import gettext_lazy as _

# Import models from the current app
from .models import (
    BusinessChallenge,
    CompanyNeed,
    Team,
    TeamMembership,
    PreferenceApplication,
    ConnectionRequest
)

# Import external models (Ensure 'profiles' app exists and is installed)
from profiles.models import ExpertSkill

logger = logging.getLogger(__name__)


# ==============================================================================
# UI MIXINS
# Standardized Tailwind CSS styling for all forms.
# ==============================================================================

class TailwindFormMixin:
    """
    A Mixin that injects Tailwind CSS classes into Django form widgets.
    Ensures a consistent UI/UX across the platform without repetitive HTML in templates.
    """

    # Standard Styles
    INPUT_CSS = (
        "w-full px-4 py-2.5 bg-slate-50 border border-slate-200 rounded-lg "
        "focus:bg-white focus:ring-2 focus:ring-slate-900 focus:border-transparent "
        "outline-none transition-all text-sm font-semibold text-slate-800 placeholder-slate-400"
    )

    TEXTAREA_CSS = (
        "w-full px-4 py-3 bg-slate-50 border border-slate-200 rounded-lg "
        "focus:bg-white focus:ring-2 focus:ring-slate-900 focus:border-transparent "
        "outline-none transition-all text-sm text-slate-600 leading-relaxed resize-none"
    )

    SELECT_CSS = (
        "w-full px-4 py-2.5 bg-slate-50 border border-slate-200 rounded-lg "
        "focus:bg-white focus:ring-2 focus:ring-slate-900 outline-none "
        "text-sm font-bold text-slate-700 cursor-pointer"
    )

    CHECKBOX_CSS = (
        "w-4 h-4 text-slate-900 border-slate-300 rounded focus:ring-slate-900 "
        "cursor-pointer"
    )

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)

        # Iterate over all fields to apply styles based on widget type
        for field_name, field in self.fields.items():
            widget = field.widget

            # Text Inputs, URL, Email, Number, Password
            if isinstance(widget,
                          (forms.TextInput, forms.URLInput, forms.EmailInput, forms.NumberInput, forms.PasswordInput)):
                widget.attrs.update({'class': self.INPUT_CSS})

            # Text Areas
            elif isinstance(widget, forms.Textarea):
                widget.attrs.update({'class': self.TEXTAREA_CSS})

            # Select / Dropdowns
            elif isinstance(widget, (forms.Select, forms.SelectMultiple)):
                widget.attrs.update({'class': self.SELECT_CSS})

            # Checkboxes
            elif isinstance(widget, forms.CheckboxInput):
                widget.attrs.update({'class': self.CHECKBOX_CSS})

            # Date Inputs
            elif isinstance(widget, (forms.DateInput, forms.DateTimeInput)):
                widget.attrs.update({'class': self.INPUT_CSS})


# ==============================================================================
# SECTION 1: BUSINESS CHALLENGES & NEEDS
# ==============================================================================

class BusinessChallengeForm(TailwindFormMixin, forms.ModelForm):
    """
    Form for Founders to post technical or business blockers.
    """

    class Meta:
        model = BusinessChallenge
        fields = ['title', 'description']
        widgets = {
            'title': forms.TextInput(attrs={
                'placeholder': 'What is your main technical blocker?'
            }),
            'description': forms.Textarea(attrs={
                'placeholder': 'Explain the context, current tools, and what success looks like...',
                'rows': 8
            }),
        }
        labels = {
            'title': _("Short Title"),
            'description': _("Tell us about the problem"),
        }


class CompanyNeedForm(TailwindFormMixin, forms.ModelForm):
    """
    Form for creating Job/Role postings.
    Includes custom logic to handle comma-separated skill tags.
    """
    # Virtual field for UI-friendly skill entry
    skills_input = forms.CharField(
        required=False,
        label=_("Required Skills"),
        help_text=_("Separate with commas (e.g. Django, Tailwind, Product Management)"),
        widget=forms.TextInput(attrs={'placeholder': 'Python, React, AWS...'})
    )

    class Meta:
        model = CompanyNeed
        fields = ['title', 'category', 'arrangement', 'location', 'description']
        widgets = {
            'title': forms.TextInput(attrs={'placeholder': 'e.g. Founding Engineer'}),
            'location': forms.TextInput(attrs={'placeholder': 'City, Country or Remote'}),
            'description': forms.Textarea(attrs={'rows': 5, 'placeholder': 'Describe the role responsibilities...'}),
        }

    def save(self, commit=True):
        """
        Overridden save method to process the 'skills_input' string
        and associate ExpertSkill objects.
        """
        instance = super().save(commit=False)

        if commit:
            instance.save()

            # 1. Process the input string
            raw_skills = self.cleaned_data.get('skills_input', '')
            skill_names = [s.strip() for s in raw_skills.split(',') if s.strip()]

            # 2. Clear old skills (if editing) and add new ones
            if skill_names:
                instance.required_skills.clear()
                for name in skill_names:
                    # Get existing skill or create a new one (case-insensitive usually handled by model, here simple)
                    skill, created = ExpertSkill.objects.get_or_create(name=name)
                    instance.required_skills.add(skill)

            # Save M2M relationships
            self.save_m2m()

        return instance


# ==============================================================================
# SECTION 2: TEAM & COLLABORATION
# ==============================================================================

class TeamForm(TailwindFormMixin, forms.ModelForm):
    """
    Form for creating a new Team entity (Startup, Project, or Hackathon group).
    """

    class Meta:
        model = Team
        fields = ['name', 'type', 'mission', 'is_recruiting']
        widgets = {
            'name': forms.TextInput(attrs={
                'placeholder': 'e.g. Project Phoenix or Alpha Labs'
            }),
            'mission': forms.Textarea(attrs={
                'placeholder': 'Explain your goal, values, and what you want to achieve...',
                'rows': 4
            }),
        }
        labels = {
            'is_recruiting': _("Are you looking for new members?"),
        }
        help_texts = {
            'name': _("Pick a unique name that represents your group."),
        }


class TeamMembershipForm(TailwindFormMixin, forms.ModelForm):
    """
    Form for adding or editing a member's role within a team.
    """

    class Meta:
        model = TeamMembership
        fields = ['role', 'category']
        widgets = {
            'role': forms.TextInput(attrs={
                'placeholder': 'e.g. Lead Designer, Backend Developer, or Mentor'
            }),
        }
        labels = {
            'role': _("Your Functional Title"),
            'category': _("Membership Level"),
        }


# ==============================================================================
# SECTION 3: MARKETPLACE APPLICATIONS
# ==============================================================================

class PreferenceApplicationForm(TailwindFormMixin, forms.ModelForm):
    """
    Form for Talents (Experts/Students) to define their ideal job/internship.
    Used by Admins for matchmaking.
    """

    class Meta:
        model = PreferenceApplication
        fields = [
            'target_role_title',
            'seeking',
            'preferred_location',
            'available_from',
            'ideal_company_desc',
            'min_pay_expectation',
            'value_proposition'
        ]
        widgets = {
            'target_role_title': forms.TextInput(attrs={'placeholder': 'e.g. Senior Frontend Engineer'}),
            'preferred_location': forms.TextInput(attrs={'placeholder': 'e.g. Remote or Addis Ababa'}),
            # Ensure HTML5 date picker is used
            'available_from': forms.DateInput(attrs={'type': 'date'}),
            'ideal_company_desc': forms.Textarea(attrs={
                'rows': 3,
                'placeholder': 'Culture, industry, or specific company size...'
            }),
            'min_pay_expectation': forms.TextInput(attrs={'placeholder': 'Monthly ETB or Equity preference'}),
            'value_proposition': forms.Textarea(attrs={
                'rows': 4,
                'placeholder': 'Why should a company hire you? Focus on results.'
            }),
        }
        labels = {
            'target_role_title': _("What is your dream role?"),
            'value_proposition': _("Your Elevator Pitch"),
            'ideal_company_desc': _("Ideal Company Culture"),
        }


class ConnectionRequestForm(TailwindFormMixin, forms.ModelForm):
    """
    Form for 'Concierge' requests where users ask for specific introductions
    (e.g., finding an Investor or a Mentor).
    """

    class Meta:
        model = ConnectionRequest
        fields = ['title', 'description', 'target_people_description']
        widgets = {
            'title': forms.TextInput(attrs={
                'placeholder': 'e.g., Looking for a Fintech Mentor or Seed Investor'
            }),
            'description': forms.Textarea(attrs={
                'placeholder': 'Tell us what you are working on and why you need this connection now...',
                'rows': 4
            }),
            'target_people_description': forms.Textarea(attrs={
                'placeholder': 'e.g., Someone who has experience scaling SaaS in East Africa...',
                'rows': 4
            }),
        }
        labels = {
            'title': _("Request Headline"),
            'description': _("Your Context"),
            'target_people_description': _("Who do you want to meet?"),
        }