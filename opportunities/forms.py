# opportunities/forms.py

from django import forms
from django.utils.translation import gettext_lazy as _
from .models import JobPost, Skill
# Assuming CompanyMember is in profiles.models based on your architecture
from profiles.models import CompanyMember

# opportunities/forms.py
from django import forms
from django.utils.translation import gettext_lazy as _
from .models import JobPost
from profiles.models import CompanyMember


class OpportunitySubmissionForm(forms.ModelForm):
    post_as = forms.ChoiceField(
        label=_("Post As"),
        required=True
    )

    class Meta:
        model = JobPost
        # REMOVED 'required_skills' for V1 to fix the empty box UX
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

        # Make non-essential fields strictly optional in the form
        self.fields['cover_image'].required = False
        self.fields['location'].required = False
        self.fields['compensation_text'].required = False
        self.fields['is_remote'].required = False

        choices = [('USER', f'Myself ({self.user.full_name})')]

        if self.user:
            valid_memberships = CompanyMember.objects.filter(
                user=self.user, role__in=['OWNER', 'ADMIN'], is_active=True
            ).select_related('company')

            for membership in valid_memberships:
                choices.append((f"COMPANY_{membership.company.id}", f"{membership.company.name} (Company)"))

            if self.user.role == 'ADMIN' or self.user.is_staff:
                choices.append(('OFFICIAL_ADMIN', '🌟 Official CoreLink Admin Post'))

        self.fields['post_as'].choices = choices

        # 🔥 NEW LOGIC FOR EDIT MODE: Pre-fill the "Post As" dropdown
        if self.instance and self.instance.pk:
            if self.instance.is_official_admin_post:
                self.initial['post_as'] = 'OFFICIAL_ADMIN'
            elif self.instance.company:
                self.initial['post_as'] = f"COMPANY_{self.instance.company.id}"
            else:
                self.initial['post_as'] = 'USER'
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