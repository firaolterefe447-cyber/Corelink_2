# profiles/forms.py
from django import forms
from django.core.exceptions import ValidationError
from django.utils.translation import gettext_lazy as _
from django.utils import timezone
from django.core.files.uploadedfile import UploadedFile
# ==============================================================================
# 0. MODEL IMPORTS
# ==============================================================================
try:
    from accounts.models import CustomUser, UniversalSocialLink, UniversalContactMethod
except ImportError:
    pass

from .models import (
    ExpertProfile, ExpertHeadline, ExpertSkill, ExpertCredential,
    ExpertProject, ProjectGalleryImage, ExpertExperience, JobPreference, ExpertThought,
    VisionaryProfile, Certification, Project, ProjectImage,
    LearningTarget, GrowthLog, VisionBlock,
    Company, CompanyMember, CompanyService, ServiceGalleryImage,
    CompanyMilestone, CompanyNews, NewsGalleryImage, CompanySocialLink, CompanyContactMethod,
    FounderProfile
)


# ==============================================================================
# 1. STYLING MIXIN (FIXED & SAFER)
# ==============================================================================

class TailwindFormMixin:
    """
    Injects Tailwind CSS classes.
    FIXED: Removed aggressive auto-placeholder logic that caused crashes.
    """

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)

        ICONS = {
            'mail': "%3Csvg xmlns='http://www.w3.org/2000/svg' fill='none' viewBox='0 0 24 24' stroke='%2394a3b8' stroke-width='2'%3E%3Cpath stroke-linecap='round' stroke-linejoin='round' d='M3 8l7.89 5.26a2 2 0 002.22 0L21 8M5 19h14a2 2 0 002-2V7a2 2 0 00-2-2H5a2 2 0 00-2-2H5a2 2 0 00-2 2v10a2 2 0 002 2z' /%3E%3C/svg%3E",
            'link': "%3Csvg xmlns='http://www.w3.org/2000/svg' fill='none' viewBox='0 0 24 24' stroke='%2394a3b8' stroke-width='2'%3E%3Cpath stroke-linecap='round' stroke-linejoin='round' d='M13.828 10.172a4 4 0 00-5.656 0l-4 4a4 4 0 105.656 5.656l1.102-1.101m-.758-4.899a4 4 0 005.656 0l4-4a4 4 0 00-5.656-5.656l-1.1 1.1' /%3E%3C/svg%3E",
            'calendar': "%3Csvg xmlns='http://www.w3.org/2000/svg' fill='none' viewBox='0 0 24 24' stroke='%2394a3b8' stroke-width='2'%3E%3Cpath stroke-linecap='round' stroke-linejoin='round' d='M8 7V3m8 4V3m-9 8h10M5 21h14a2 2 0 002-2V7a2 2 0 00-2-2V7a2 2 0 00-2-2H5a2 2 0 00-2-2H5a2 2 0 00-2 2v12a2 2 0 002 2z' /%3E%3C/svg%3E",
            'chevron': "%3Csvg xmlns='http://www.w3.org/2000/svg' fill='none' viewBox='0 0 24 24' stroke='%2394a3b8' stroke-width='2'%3E%3Cpath stroke-linecap='round' stroke-linejoin='round' d='M19 9l-7 7-7-7' /%3E%3C/svg%3E",
        }

        for field_name, field in self.fields.items():
            widget = field.widget

            # Base CSS
            base_css = (
                "block w-full bg-slate-50 border border-slate-300 rounded-lg "
                "text-sm font-medium text-slate-800 placeholder-slate-400 "
                "focus:bg-white focus:border-emerald-500 focus:ring-2 focus:ring-emerald-500/20 "
                "outline-none transition-all duration-200 ease-in-out shadow-sm hover:border-emerald-300"
            )
            extra_css = " px-4 py-2.5"

            if isinstance(widget, (forms.EmailInput,)):
                extra_css = f" pl-10 py-2.5 bg-[url('data:image/svg+xml,{ICONS['mail']}')] bg-no-repeat bg-[left_0.75rem_center] bg-[length:1.25rem]"
            elif isinstance(widget, (forms.URLInput,)) or field_name in ['link', 'website', 'url']:
                extra_css = f" pl-10 py-2.5 bg-[url('data:image/svg+xml,{ICONS['link']}')] bg-no-repeat bg-[left_0.75rem_center] bg-[length:1.25rem]"
            elif isinstance(widget, (forms.DateInput,)) or 'date' in field_name:
                extra_css = f" pl-10 py-2.5 bg-[url('data:image/svg+xml,{ICONS['calendar']}')] bg-no-repeat bg-[left_0.75rem_center] bg-[length:1.25rem]"
                widget.attrs['type'] = 'date'
            elif isinstance(widget, forms.Select):
                extra_css = f" px-4 py-2.5 appearance-none bg-[url('data:image/svg+xml,{ICONS['chevron']}')] bg-no-repeat bg-[right_0.75rem_center] bg-[length:1rem] pr-10"
            elif isinstance(widget, forms.Textarea):
                extra_css = " px-4 py-3 h-32 leading-relaxed resize-y"
            elif isinstance(widget, (forms.FileInput, forms.ClearableFileInput)):
                base_css = "block w-full text-sm text-slate-500 file:mr-4 file:py-2 file:px-4 file:rounded-full file:border-0 file:text-sm file:font-bold file:bg-emerald-50 file:text-emerald-700 hover:file:bg-emerald-100 cursor-pointer border-dashed border-2 bg-white"
                extra_css = " py-2"

            existing_classes = widget.attrs.get('class', '')
            widget.attrs['class'] = f"{existing_classes} {base_css} {extra_css}".strip()

            # SAFE PLACEHOLDER LOGIC: Only apply if label exists and is a string
            if not widget.attrs.get('placeholder'):
                if field.label and isinstance(field.label, str):
                    widget.attrs['placeholder'] = f"Enter {field.label.lower()}..."
                elif field.label is None:
                    # Fallback for fields without labels
                    widget.attrs['placeholder'] = "Enter value..."


# ==============================================================================
# 2. EXPERT FORMS
# ==============================================================================

class ExpertBioForm(TailwindFormMixin, forms.ModelForm):
    class Meta:
        model = ExpertProfile
        fields = [
            'location', 'years_experience', 'right_now', 'bio_narrative',
            'current_search', 'collaboration_status', 'cv_file'
        ]
        widgets = {
            'bio_narrative': forms.Textarea(attrs={'rows': 6}),
            'right_now': forms.Textarea(attrs={'rows': 2}),
        }

    def clean_cv_file(self):
        cv = self.cleaned_data.get('cv_file')

        # FIX: Only validate size/extension if the user is uploading a NEW file.
        # This prevents FileNotFoundError when updating text fields on an existing profile.
        if cv and isinstance(cv, UploadedFile):
            if not cv.name.lower().endswith('.pdf'):
                raise ValidationError(_("CV must be a PDF document."))
            if cv.size > 5 * 1024 * 1024:
                raise ValidationError(_("CV file size must be under 5MB."))

        return cv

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
        widgets = {'description': forms.Textarea(attrs={'rows': 3})}

    def clean(self):
        cleaned_data = super().clean()
        start = cleaned_data.get('start_date')
        end = cleaned_data.get('end_date')
        is_current = cleaned_data.get('is_current')

        if is_current:
            cleaned_data['end_date'] = None
        elif end and start and end < start:
            self.add_error('end_date', _("End date cannot be earlier than start date."))
        return cleaned_data


from django import forms

class ExpertCredentialForm(TailwindFormMixin, forms.ModelForm):
    class Meta:
        model = ExpertCredential
        fields = ['institution', 'degree_title', 'year', 'personal_reflection', 'verification_file']
        widgets = {
            'personal_reflection': forms.Textarea(attrs={
                'rows': 4,
                'placeholder': 'Share what you learned, key takeaways, or your major achievements...'
            }),
        }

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
        fields =[
            'headline', 'institution', 'current_title', 'field_of_interest',
            'location', 'right_now', 'bio_narrative', 'current_search',
            'collaboration_status'
        ]
        widgets = {
            'bio_narrative': forms.Textarea(attrs={'rows': 6}),
            'right_now': forms.Textarea(attrs={'rows': 2}),
        }
class CertificationForm(TailwindFormMixin, forms.ModelForm):
    class Meta:
        model = Certification
        fields = ['name', 'issuing_organization', 'issue_date', 'certificate_file', 'learning_reflection',
                  'key_takeaways', 'certificate_link']


class VisionaryProjectForm(TailwindFormMixin, forms.ModelForm):
    class Meta:
        model = Project
        fields = ['name', 'problem', 'solution', 'link']
        widgets = {
            'problem': forms.Textarea(attrs={'rows': 3}),
            'solution': forms.Textarea(attrs={'rows': 3}),
        }


class LearningTargetForm(TailwindFormMixin, forms.ModelForm):
    class Meta:
        model = LearningTarget
        fields = ['skill_name', 'status', 'progress_bar', 'learning_motivation']


class GrowthLogForm(TailwindFormMixin, forms.ModelForm):
    class Meta:
        model = GrowthLog
        fields = ['category', 'title', 'narrative', 'daily_photo']


class VisionBlockForm(TailwindFormMixin, forms.ModelForm):
    class Meta:
        model = VisionBlock
        fields = ['title', 'content', 'order']


# ==============================================================================
# 4. COMPANY FORMS
# ==============================================================================

class CompanyProfileUpdateForm(TailwindFormMixin, forms.ModelForm):
    class Meta:
        model = Company
        fields = ['name', 'sector', 'location', 'operating_since', 'mission_stmt', 'is_hiring', 'looking_for', 'logo',
                  'cover_image']
        help_texts = {'slug': _("Auto-generated. Keep unique.")}

    def clean_operating_since(self):
        year = self.cleaned_data.get('operating_since')
        if year and (year < 1900 or year > timezone.now().year + 1):
            raise ValidationError(_("Please enter a valid operating year."))
        return year


class CompanyNewsForm(TailwindFormMixin, forms.ModelForm):
    class Meta:
        model = CompanyNews
        fields = ['title', 'excerpt', 'content', 'cover_image', 'is_published']


class CompanyServiceForm(TailwindFormMixin, forms.ModelForm):
    class Meta:
        model = CompanyService
        fields = ['name', 'description', 'is_active']


class CompanyMilestoneForm(TailwindFormMixin, forms.ModelForm):
    class Meta:
        model = CompanyMilestone
        fields = ['year', 'title', 'description']


class AddCompanyMemberForm(TailwindFormMixin, forms.Form):
    """Secure form for an OWNER to invite an existing user to manage the company."""
    user_identifier = forms.CharField(
        label=_("User ID or Phone"),
        help_text=_("Enter the CoreLink ID (e.g., VIS-2025) or registered phone number."),
        widget=forms.TextInput(attrs={'placeholder': 'Search user...'})
    )
    job_title = forms.CharField(max_length=100)
    role = forms.ChoiceField(choices=CompanyMember.Role.choices, initial=CompanyMember.Role.EDITOR)


# ==============================================================================
# 5. FOUNDER FORMS
# ==============================================================================

class FounderPersonalUpdateForm(TailwindFormMixin, forms.ModelForm):
    class Meta:
        model = FounderProfile
        fields = ['right_now', 'current_search', 'collaboration_status']
        widgets = {
            'right_now': forms.Textarea(attrs={'rows': 3}),
        }


# ==============================================================================
# 6. EXTERNAL / ASSET FORMS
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


class CompanySocialLinkForm(TailwindFormMixin, forms.ModelForm):
    class Meta:
        model = CompanySocialLink
        fields = ['platform', 'url', 'order']


class CompanyContactMethodForm(TailwindFormMixin, forms.ModelForm):
    class Meta:
        model = CompanyContactMethod
        fields = ['label', 'value']


class ServiceGalleryImageForm(TailwindFormMixin, forms.ModelForm):
    class Meta:
        model = ServiceGalleryImage
        fields = ['image', 'caption']