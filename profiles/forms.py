from django import forms
from django.core.exceptions import ValidationError
from django.utils.translation import gettext_lazy as _
from django.utils import timezone

# ==============================================================================
# 0. MODEL IMPORTS (ALL CLEANLY AT THE TOP)
# ==============================================================================
from accounts.models import CustomUser, UniversalSocialLink, UniversalContactMethod
from .models import (
    # Expert Models
    ExpertProfile, ExpertHeadline, ExpertSkill, ExpertCredential,
    ExpertProject, ProjectGalleryImage, ExpertExperience, JobPreference, ExpertThought,
    # Visionary Models
    VisionaryProfile, Certification, Project, ProjectImage,
    LearningTarget, GrowthLog, VisionBlock,
    # Founder & Company Models
    FounderProfile, Company, CompanyMember, CompanyService, ServiceGalleryImage,
    CompanyMilestone, CompanyNews, NewsGalleryImage
)

class MultipleFileInput(forms.ClearableFileInput):
    allow_multiple_selected = True

# ==============================================================================
# 1. TAILWIND STYLING MIXIN
# ==============================================================================
class TailwindFormMixin:
    """
    Supercharged Mixin: Adds Icons, Hover Effects, and Pro Typography.
    Injects Tailwind classes directly into widget attributes.
    """
    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)

        ICONS = {
            'user': "%3Csvg xmlns='http://www.w3.org/2000/svg' fill='none' viewBox='0 0 24 24' stroke='%2394a3b8' stroke-width='2'%3E%3Cpath stroke-linecap='round' stroke-linejoin='round' d='M16 7a4 4 0 11-8 0 4 4 0 018 0zM12 14a7 7 0 00-7 7h14a7 7 0 00-7-7z' /%3E%3C/svg%3E",
            'mail': "%3Csvg xmlns='http://www.w3.org/2000/svg' fill='none' viewBox='0 0 24 24' stroke='%2394a3b8' stroke-width='2'%3E%3Cpath stroke-linecap='round' stroke-linejoin='round' d='M3 8l7.89 5.26a2 2 0 002.22 0L21 8M5 19h14a2 2 0 002-2V7a2 2 0 00-2-2H5a2 2 0 00-2-2H5a2 2 0 00-2 2v10a2 2 0 002 2z' /%3E%3C/svg%3E",
            'lock': "%3Csvg xmlns='http://www.w3.org/2000/svg' fill='none' viewBox='0 0 24 24' stroke='%2394a3b8' stroke-width='2'%3E%3Cpath stroke-linecap='round' stroke-linejoin='round' d='M12 15v2m-6 4h12a2 2 0 002-2v-6a2 2 0 00-2-2H6a2 2 0 00-2-2H6a2 2 0 00-2 2v6a2 2 0 002 2zm10-10V7a4 4 0 00-8 0v4h8z' /%3E%3C/svg%3E",
            'calendar': "%3Csvg xmlns='http://www.w3.org/2000/svg' fill='none' viewBox='0 0 24 24' stroke='%2394a3b8' stroke-width='2'%3E%3Cpath stroke-linecap='round' stroke-linejoin='round' d='M8 7V3m8 4V3m-9 8h10M5 21h14a2 2 0 002-2V7a2 2 0 00-2-2V7a2 2 0 00-2-2H5a2 2 0 00-2-2H5a2 2 0 00-2 2v12a2 2 0 002 2z' /%3E%3C/svg%3E",
            'link': "%3Csvg xmlns='http://www.w3.org/2000/svg' fill='none' viewBox='0 0 24 24' stroke='%2394a3b8' stroke-width='2'%3E%3Cpath stroke-linecap='round' stroke-linejoin='round' d='M13.828 10.172a4 4 0 00-5.656 0l-4 4a4 4 0 105.656 5.656l1.102-1.101m-.758-4.899a4 4 0 005.656 0l4-4a4 4 0 00-5.656-5.656l-1.1 1.1' /%3E%3C/svg%3E",
            'chevron': "%3Csvg xmlns='http://www.w3.org/2000/svg' fill='none' viewBox='0 0 24 24' stroke='%2394a3b8' stroke-width='2'%3E%3Cpath stroke-linecap='round' stroke-linejoin='round' d='M19 9l-7 7-7-7' /%3E%3C/svg%3E"
        }

        for field_name, field in self.fields.items():
            widget = field.widget
            base_css = (
                "w-full bg-slate-50 border border-slate-200 rounded-xl "
                "text-sm font-bold text-slate-800 placeholder-slate-400 "
                "focus:bg-white focus:border-emerald-500 focus:ring-4 focus:ring-emerald-500/10 "
                "outline-none transition-all duration-200 ease-in-out shadow-sm hover:border-slate-300"
            )
            extra_css = " px-4 py-3"

            if isinstance(widget, forms.EmailInput) or 'email' in field_name:
                extra_css = f" pl-11 py-3 bg-[url('data:image/svg+xml,{ICONS['mail']}')] bg-no-repeat bg-[left_1rem_center] bg-[length:1.2rem]"
            elif isinstance(widget, forms.URLInput) or 'url' in field_name or 'link' in field_name or 'website' in field_name:
                extra_css = f" pl-11 py-3 bg-[url('data:image/svg+xml,{ICONS['link']}')] bg-no-repeat bg-[left_1rem_center] bg-[length:1.2rem]"
            elif isinstance(widget, forms.DateInput) or 'date' in field_name:
                extra_css = f" pl-11 py-3 bg-[url('data:image/svg+xml,{ICONS['calendar']}')] bg-no-repeat bg-[left_1rem_center] bg-[length:1.2rem]"
            elif isinstance(widget, forms.PasswordInput):
                extra_css = f" pl-11 py-3 bg-[url('data:image/svg+xml,{ICONS['lock']}')] bg-no-repeat bg-[left_1rem_center] bg-[length:1.2rem]"
            elif isinstance(widget, forms.Select):
                extra_css = f" px-4 py-3 appearance-none bg-[url('data:image/svg+xml,{ICONS['chevron']}')] bg-no-repeat bg-[right_1rem_center] bg-[length:1.2rem] cursor-pointer"
            elif isinstance(widget, forms.CheckboxInput):
                base_css = "w-5 h-5 text-emerald-600 bg-slate-100 border-slate-300 rounded focus:ring-emerald-500 focus:ring-offset-0 cursor-pointer"
                extra_css = ""
            elif isinstance(widget, forms.Textarea):
                extra_css = " px-4 py-3 h-32 resize-none leading-relaxed"
            elif isinstance(widget, forms.FileInput):
                base_css = "block w-full text-sm text-slate-500 file:mr-4 file:py-2 file:px-4 file:rounded-full file:border-0 file:text-sm file:font-semibold file:bg-emerald-50 file:text-emerald-700 hover:file:bg-emerald-100 cursor-pointer"
                extra_css = ""

            existing_classes = widget.attrs.get('class', '')
            widget.attrs['class'] = f"{existing_classes} {base_css} {extra_css}".strip()

# ==============================================================================
# 2. EXPERT FORMS
# ==============================================================================
class ExpertBioForm(TailwindFormMixin, forms.ModelForm):
    class Meta:
        model = ExpertProfile
        fields = ['location', 'years_experience', 'right_now', 'bio_narrative', 'current_search', 'collaboration_status', 'cv_file']
        widgets = {
            'location': forms.TextInput(attrs={'placeholder': 'e.g. Addis Ababa'}),
            'years_experience': forms.NumberInput(attrs={'placeholder': 'e.g. 3', 'min': '0'}),
            'right_now': forms.Textarea(attrs={'rows': 3, 'placeholder': 'What are you working on this week?'}),
            'bio_narrative': forms.Textarea(attrs={'rows': 10, 'placeholder': 'Tell your professional story...'}),
            'current_search': forms.Select(),
            'collaboration_status': forms.Select(),
            'cv_file': forms.FileInput(attrs={'accept': '.pdf'}),
        }

class ExpertHeadlineForm(TailwindFormMixin, forms.ModelForm):
    class Meta:
        model = ExpertHeadline
        fields = ['title', 'is_primary']

class ExpertSkillForm(TailwindFormMixin, forms.ModelForm):
    class Meta:
        model = ExpertSkill
        fields = ['name', 'level', 'description']

class ExpertCVForm(TailwindFormMixin, forms.ModelForm):
    class Meta:
        model = ExpertProfile
        fields = ['cv_file']

class ProjectForm(TailwindFormMixin, forms.ModelForm):
    class Meta:
        model = ExpertProject
        fields = ['title', 'role', 'client_name', 'description']

class ExperienceForm(TailwindFormMixin, forms.ModelForm):
    class Meta:
        model = ExpertExperience
        fields = ['company_name', 'role_title', 'start_date', 'end_date', 'is_current', 'location_type', 'description']
        widgets = {
            'start_date': forms.DateInput(attrs={'type': 'date'}),
            'end_date': forms.DateInput(attrs={'type': 'date'}),
        }

    def clean(self):
        cleaned_data = super().clean()
        if not cleaned_data.get('is_current') and cleaned_data.get('end_date') and cleaned_data.get('start_date'):
            if cleaned_data.get('end_date') < cleaned_data.get('start_date'):
                self.add_error('end_date', _("End date cannot be before start date."))
        if cleaned_data.get('is_current'):
            cleaned_data['end_date'] = None
        return cleaned_data

class ExpertCredentialForm(TailwindFormMixin, forms.ModelForm):
    class Meta:
        model = ExpertCredential
        fields = ['institution', 'degree_title', 'year', 'verification_file']

class JobPreferenceForm(TailwindFormMixin, forms.ModelForm):
    class Meta:
        model = JobPreference
        fields = ['role_title', 'work_arrangement', 'commitment_type', 'description']

class ExpertThoughtForm(TailwindFormMixin, forms.ModelForm):
    class Meta:
        model = ExpertThought
        fields = ['title', 'content', 'visibility']

# ==============================================================================
# 3. VISIONARY FORMS
# ==============================================================================
class VisionaryBioForm(TailwindFormMixin, forms.ModelForm):
    class Meta:
        model = VisionaryProfile
        fields = ['headline', 'institution', 'current_title', 'field_of_interest', 'location', 'right_now', 'bio_narrative', 'current_search', 'collaboration_status']
        widgets = {
            'right_now': forms.Textarea(attrs={'rows': 3}),
            'bio_narrative': forms.Textarea(attrs={'rows': 10}),
        }

class CertificationForm(TailwindFormMixin, forms.ModelForm):
    class Meta:
        model = Certification
        fields = ['name', 'issuing_organization', 'issue_date', 'certificate_file', 'learning_reflection', 'key_takeaways', 'certificate_link']
        widgets = {'issue_date': forms.DateInput(attrs={'type': 'date'})}

class VisionaryProjectForm(TailwindFormMixin, forms.ModelForm):
    class Meta:
        model = Project
        fields = ['name', 'problem', 'solution', 'link']

class LearningTargetForm(TailwindFormMixin, forms.ModelForm):
    class Meta:
        model = LearningTarget
        fields = ['skill_name', 'status', 'progress_bar', 'learning_motivation']

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        self.fields['status'].empty_label = "👇 CLICK TO SELECT STATUS"

class GrowthLogForm(TailwindFormMixin, forms.ModelForm):
    class Meta:
        model = GrowthLog
        fields = ['category', 'title', 'narrative', 'daily_photo']

class VisionBlockForm(TailwindFormMixin, forms.ModelForm):
    class Meta:
        model = VisionBlock
        fields = ['title', 'content', 'order']

# ==============================================================================
# 4. SHARED NETWORK & MEDIA FORMS
# ==============================================================================
class IdentityMediaForm(forms.ModelForm):
    class Meta:
        model = CustomUser
        fields = ['avatar', 'cover_image']

class SocialLinkForm(TailwindFormMixin, forms.ModelForm):
    class Meta:
        model = UniversalSocialLink
        fields = ['platform_name', 'url', 'icon_slug']
        widgets = {'icon_slug': forms.TextInput(attrs={'class': 'hidden'})}

class ContactMethodForm(TailwindFormMixin, forms.ModelForm):
    class Meta:
        model = UniversalContactMethod
        fields = ['type', 'value']

class ProjectGalleryImageForm(TailwindFormMixin, forms.ModelForm):
    class Meta:
        model = ProjectGalleryImage
        fields = ['image', 'caption']

class VisionaryProjectImageForm(TailwindFormMixin, forms.ModelForm):
    class Meta:
        model = ProjectImage
        fields = ['file', 'caption']

# ==============================================================================
# 5. FOUNDER & COMPANY FORMS
# ==============================================================================
class CompanyServiceForm(forms.ModelForm):
    class Meta:
        model = CompanyService
        fields = ['name', 'description', 'is_active']

class CompanyMilestoneForm(forms.ModelForm):
    class Meta:
        model = CompanyMilestone
        fields = ['year', 'title', 'description']

class CompanyNewsForm(forms.ModelForm):
    class Meta:
        model = CompanyNews
        fields = ['title', 'excerpt', 'content', 'cover_image', 'is_published']

class CompanyProfileUpdateForm(TailwindFormMixin, forms.ModelForm):
    """Form for updating the independent Business Entity."""
    class Meta:
        model = Company
        fields = ['name', 'sector', 'location', 'operating_since', 'mission_stmt', 'is_hiring', 'looking_for', 'logo', 'cover_image']
        widgets = {
            'operating_since': forms.NumberInput(attrs={'placeholder': 'YYYY'}),
            'mission_stmt': forms.Textarea(attrs={'rows': 4}),
        }

class FounderPersonalUpdateForm(TailwindFormMixin, forms.ModelForm):
    """Form for updating the Founder's personal human data."""
    class Meta:
        model = FounderProfile
        fields = ['right_now', 'current_search', 'collaboration_status']
        widgets = {
            'right_now': forms.Textarea(attrs={'rows': 3}),
        }

class AddCompanyMemberForm(TailwindFormMixin, forms.Form):
    """Secure form for an OWNER to invite an existing user to manage the company."""
    user_identifier = forms.CharField(
        label=_("User Phone or CoreLink ID"),
        help_text=_("Enter the registered phone number or public ID of the person you want to add."),
        widget=forms.TextInput(attrs={'placeholder': 'e.g. +251... or VIS-2024-001'})
    )
    job_title = forms.CharField(
        label=_("Job Title"),
        help_text=_("Their official role in the company (e.g. CTO, Marketing Lead)."),
        widget=forms.TextInput(attrs={'placeholder': 'e.g. Chief Technology Officer'})
    )
    role = forms.ChoiceField(
        label=_("Access Level"),
        choices=[
            ('ADMIN', 'Admin (Can edit company profile)'),
            ('EDITOR', 'Editor (Can only post news/services)'),
        ],
        help_text=_("Admins can edit everything. Editors can only manage content.")
    )