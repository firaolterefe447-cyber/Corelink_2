# opportunities/forms.py

from django import forms
from django.utils.translation import gettext_lazy as _
from .models import JobPost, Skill

from profiles.models import CompanyMember

# opportunities/forms.py
from django import forms
from django.utils.translation import gettext_lazy as _
from .models import JobPost
from profiles.models import CompanyMember

from django import forms
from django.utils.translation import gettext_lazy as _



from django import forms
from django.utils.translation import gettext_lazy as _

import uuid

class OpportunitySubmissionForm(forms.ModelForm):
    post_as = forms.ChoiceField(
        label=_("Post As"),
        required=True
    )

    class Meta:
        model = JobPost
        fields = [
            'title', 'job_type', 'cover_image', 'description',
            'is_remote', 'location', 'compensation_text'
        ]
        widgets = {
            'description': forms.Textarea(
                attrs={'rows': 5, 'placeholder': 'Describe the mission, requirements, and expectations...'}),
            'compensation_text': forms.TextInput(
                attrs={'placeholder': 'e.g., 15,000 ETB, Equity, or Unpaid (Optional)'}),
            'location': forms.TextInput(attrs={'placeholder': 'e.g., Addis Ababa, or Remote (Optional)'}),
        }

    def __init__(self, *args, **kwargs):
        self.user = kwargs.pop('user', None)
        super().__init__(*args, **kwargs)

        # 1. Standard Field Requirements
        self.fields['cover_image'].required = False
        self.fields['location'].required = False
        self.fields['compensation_text'].required = False
        self.fields['is_remote'].required = False

        # 2. Build Choices (Order: Company -> User -> Admin)
        choices = []
        valid_memberships = []

        if self.user:
            # Query for companies the user manages
            valid_memberships = CompanyMember.objects.filter(
                user=self.user,
                role__in=['OWNER', 'ADMIN'],
                is_active=True
            ).select_related('company')

            # PRIORITY 1: Companies (They appear at the top)
            for membership in valid_memberships:
                choices.append((f"COMPANY_{membership.company.id}", f"{membership.company.name} (Company)"))

            # PRIORITY 2: Personal Identity
            choices.append(('USER', f'Myself ({self.user.full_name})'))

            # PRIORITY 3: Admin Post
            if getattr(self.user, 'role', None) == 'ADMIN' or self.user.is_staff:
                choices.append(('OFFICIAL_ADMIN', '🌟 Official CoreLink Admin Post'))

        # Assign choices to field
        self.fields['post_as'].choices = choices

        # 3. Handle Initial Selection (The "Default" displayed value)
        if self.instance and self.instance.pk:
            # Edit Mode: Use existing data
            if self.instance.is_official_admin_post:
                default_val = 'OFFICIAL_ADMIN'
            elif self.instance.company:
                default_val = f"COMPANY_{self.instance.company.id}"
            else:
                default_val = 'USER'
        else:
            # Create Mode: Default to Company if available, else User
            if valid_memberships:
                default_val = f"COMPANY_{valid_memberships[0].company.id}"
            else:
                default_val = 'USER'

        # Set initial value in TWO places to ensure Django catches it
        self.initial['post_as'] = default_val
        self.fields['post_as'].initial = default_val

    def clean_post_as(self):
        """Security check: Ensure user actually belongs to the company they selected."""
        data = self.cleaned_data.get('post_as')
        if data.startswith('COMPANY_'):
            company_id = data.replace('COMPANY_', '')
            exists = CompanyMember.objects.filter(
                user=self.user,
                company_id=company_id,
                role__in=['OWNER', 'ADMIN'],
                is_active=True
            ).exists()
            if not exists:
                raise forms.ValidationError("You do not have permission to post for this company.")
        return data
        # Otherwise, fall back to USER (Django default)
# opportunities/forms.py

from django import forms
from django.utils.translation import gettext_lazy as _
from .models import JobPost


class OpportunitySearchForm(forms.Form):
    """
    A smart, AI-ready search form that handles empty states and strict typing.
    """
    DATE_CHOICES = [
        ('', 'Any Time'),
        ('1', 'Last 24 Hours'),
        ('7', 'Last 7 Days'),
        ('30', 'Last 30 Days'),
    ]

    q = forms.CharField(
        required=False,
        label='Smart Search',
        widget=forms.TextInput(attrs={
            'placeholder': '🔍 Search title, skill, or company...',
            'class': 'form-control form-control-lg border-0 shadow-sm ps-4 rounded-pill',
            'style': 'background-color: #f8f9fa;'
        })
    )

    location = forms.CharField(
        required=False,
        widget=forms.TextInput(attrs={
            'placeholder': '📍 City or "Remote"',
            'class': 'form-control border-0 shadow-sm rounded-pill',
            'style': 'background-color: #f8f9fa;'
        })
    )

    job_type = forms.ChoiceField(
        choices=[('', '💼 All Types')] + JobPost.JobType.choices,
        required=False,
        widget=forms.Select(attrs={
            'class': 'form-select border-0 shadow-sm rounded-pill',
            'style': 'background-color: #f8f9fa; cursor: pointer;'
        })
    )

    days_posted = forms.ChoiceField(
        choices=DATE_CHOICES,
        required=False,
        widget=forms.Select(attrs={
            'class': 'form-select border-0 shadow-sm rounded-pill',
            'style': 'background-color: #f8f9fa; cursor: pointer;'
        })
    )

    def clean_q(self):
        # Auto-clean whitespace so " python " becomes "python"
        return self.cleaned_data['q'].strip()