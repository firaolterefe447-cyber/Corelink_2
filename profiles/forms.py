from django import forms
from django.core.exceptions import ValidationError
from django.utils.translation import gettext_lazy as _
from django.utils import timezone

# ==============================================================================
# 0. MODEL IMPORTS
# ==============================================================================
from .models import (
    # Expert Models
    ExpertProfile, ExpertHeadline, ExpertSkill, ExpertCredential,
    ExpertProject, ProjectGalleryImage, ExpertExperience, JobPreference, ExpertThought,
    # Visionary Models
    VisionaryProfile, LearningTarget, GrowthLog, VisionBlock,
    # Founder Models
    FounderProfile, CompanyService, ServiceGalleryImage, CompanyMilestone
)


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

        # --- ICON ASSETS (Encoded SVGs for CSS) ---
        ICONS = {
            'user': "%3Csvg xmlns='http://www.w3.org/2000/svg' fill='none' viewBox='0 0 24 24' stroke='%2394a3b8' stroke-width='2'%3E%3Cpath stroke-linecap='round' stroke-linejoin='round' d='M16 7a4 4 0 11-8 0 4 4 0 018 0zM12 14a7 7 0 00-7 7h14a7 7 0 00-7-7z' /%3E%3C/svg%3E",
            'mail': "%3Csvg xmlns='http://www.w3.org/2000/svg' fill='none' viewBox='0 0 24 24' stroke='%2394a3b8' stroke-width='2'%3E%3Cpath stroke-linecap='round' stroke-linejoin='round' d='M3 8l7.89 5.26a2 2 0 002.22 0L21 8M5 19h14a2 2 0 002-2V7a2 2 0 00-2-2H5a2 2 0 00-2-2H5a2 2 0 00-2 2v10a2 2 0 002 2z' /%3E%3C/svg%3E",
            'lock': "%3Csvg xmlns='http://www.w3.org/2000/svg' fill='none' viewBox='0 0 24 24' stroke='%2394a3b8' stroke-width='2'%3E%3Cpath stroke-linecap='round' stroke-linejoin='round' d='M12 15v2m-6 4h12a2 2 0 002-2v-6a2 2 0 00-2-2H6a2 2 0 00-2-2H6a2 2 0 00-2 2v6a2 2 0 002 2zm10-10V7a4 4 0 00-8 0v4h8z' /%3E%3C/svg%3E",
            'calendar': "%3Csvg xmlns='http://www.w3.org/2000/svg' fill='none' viewBox='0 0 24 24' stroke='%2394a3b8' stroke-width='2'%3E%3Cpath stroke-linecap='round' stroke-linejoin='round' d='M8 7V3m8 4V3m-9 8h10M5 21h14a2 2 0 002-2V7a2 2 0 00-2-2V7a2 2 0 00-2-2H5a2 2 0 00-2-2H5a2 2 0 00-2 2v12a2 2 0 002 2z' /%3E%3C/svg%3E",
            'link': "%3Csvg xmlns='http://www.w3.org/2000/svg' fill='none' viewBox='0 0 24 24' stroke='%2394a3b8' stroke-width='2'%3E%3Cpath stroke-linecap='round' stroke-linejoin='round' d='M13.828 10.172a4 4 0 00-5.656 0l-4 4a4 4 0 105.656 5.656l1.102-1.101m-.758-4.899a4 4 0 005.656 0l4-4a4 4 0 00-5.656-5.656l-1.1 1.1' /%3E%3C/svg%3E",
            'chevron': "%3Csvg xmlns='http://www.w3.org/2000/svg' fill='none' viewBox='0 0 24 24' stroke='%2394a3b8' stroke-width='2'%3E%3Cpath stroke-linecap='round' stroke-linejoin='round' d='M19 9l-7 7-7-7' /%3E%3C/svg%3E"
        }

        # Loop through fields to apply styling
        for field_name, field in self.fields.items():
            widget = field.widget

            # Base classes for all inputs
            base_css = (
                "w-full bg-slate-50 border border-slate-200 rounded-xl "
                "text-sm font-bold text-slate-800 placeholder-slate-400 "
                "focus:bg-white focus:border-emerald-500 focus:ring-4 focus:ring-emerald-500/10 "
                "outline-none transition-all duration-200 ease-in-out "
                "shadow-sm hover:border-slate-300"
            )

            extra_css = " px-4 py-3"

            # --- SMART ICON & WIDGET LOGIC ---
            if isinstance(widget, forms.EmailInput) or 'email' in field_name:
                extra_css = f" pl-11 py-3 bg-[url('data:image/svg+xml,{ICONS['mail']}')] bg-no-repeat bg-[left_1rem_center] bg-[length:1.2rem]"
            elif isinstance(widget,
                            forms.URLInput) or 'url' in field_name or 'link' in field_name or 'website' in field_name:
                extra_css = f" pl-11 py-3 bg-[url('data:image/svg+xml,{ICONS['link']}')] bg-no-repeat bg-[left_1rem_center] bg-[length:1.2rem]"
            elif isinstance(widget, forms.DateInput) or 'date' in field_name:
                extra_css = f" pl-11 py-3 bg-[url('data:image/svg+xml,{ICONS['calendar']}')] bg-no-repeat bg-[left_1rem_center] bg-[length:1.2rem]"
            elif isinstance(widget, forms.PasswordInput):
                extra_css = f" pl-11 py-3 bg-[url('data:image/svg+xml,{ICONS['lock']}')] bg-no-repeat bg-[left_1rem_center] bg-[length:1.2rem]"
            elif isinstance(widget, forms.Select):
                extra_css = f" px-4 py-3 appearance-none bg-[url('data:image/svg+xml,{ICONS['chevron']}')] bg-no-repeat bg-[right_1rem_center] bg-[length:1.2rem] cursor-pointer"
            elif isinstance(widget, forms.CheckboxInput):
                # Reset base css for checkboxes
                base_css = "w-5 h-5 text-emerald-600 bg-slate-100 border-slate-300 rounded focus:ring-emerald-500 focus:ring-offset-0 cursor-pointer"
                extra_css = ""
            elif isinstance(widget, forms.Textarea):
                extra_css = " px-4 py-3 h-32 resize-none leading-relaxed"
            elif isinstance(widget, forms.FileInput):
                base_css = "block w-full text-sm text-slate-500 file:mr-4 file:py-2 file:px-4 file:rounded-full file:border-0 file:text-sm file:font-semibold file:bg-emerald-50 file:text-emerald-700 hover:file:bg-emerald-100"
                extra_css = ""

            # Apply classes non-destructively
            existing_classes = widget.attrs.get('class', '')
            widget.attrs['class'] = f"{existing_classes} {base_css} {extra_css}".strip()


# ==============================================================================
# 2. BIO / MAIN PROFILE UPDATE FORMS
# ==============================================================================

class ExpertBioForm(TailwindFormMixin, forms.ModelForm):
    """
    Used for 'Edit Profile' on the Dashboard.
    """

    class Meta:
        model = ExpertProfile
        fields = ['years_experience', 'location', 'bio_narrative','cv_file']
        widgets = {
            'bio_narrative': forms.Textarea(attrs={'rows': 6, 'placeholder': 'Tell your professional story...'}),
            'location': forms.TextInput(attrs={'placeholder': 'e.g. Addis Ababa'}),
            'cv_file': forms.FileInput(),
        }


class VisionaryBioForm(TailwindFormMixin, forms.ModelForm):
    class Meta:
        model = VisionaryProfile
        fields = ['institution', 'current_title', 'location', 'bio_narrative']
        widgets = {
            'bio_narrative': forms.Textarea(attrs={'rows': 6, 'placeholder': 'Describe your learning journey...'}),
            'institution': forms.TextInput(attrs={'placeholder': 'University or Self-Taught'}),
        }


class FounderBioForm(TailwindFormMixin, forms.ModelForm):
    class Meta:
        model = FounderProfile
        fields = ['company_name', 'founder_name', 'sector', 'location', 'mission_stmt', 'cover_image']
        widgets = {
            'mission_stmt': forms.Textarea(attrs={'rows': 6, 'placeholder': 'What is your company mission?'}),
            'cover_image': forms.FileInput(),
        }


# ==============================================================================
# 3. EXPERT DASHBOARD ENTITY FORMS
# ==============================================================================

class ExpertHeadlineForm(TailwindFormMixin, forms.ModelForm):
    class Meta:
        model = ExpertHeadline
        fields = ['title', 'is_primary']
        widgets = {
            'title': forms.TextInput(attrs={'placeholder': 'e.g. Full Stack Developer'}),
        }


class ExpertSkillForm(TailwindFormMixin, forms.ModelForm):
    class Meta:
        model = ExpertSkill
        fields = ['name', 'level', 'description']
        widgets = {
            'description': forms.Textarea(attrs={'rows': 2, 'placeholder': 'Brief context (optional)'}),
            'name': forms.TextInput(attrs={'placeholder': 'e.g. Python, React'}),
        }

class ExpertCVForm(TailwindFormMixin, forms.ModelForm):
    class Meta:
        model = ExpertProfile
        fields = ['cv_file']
        widgets = {
            # 'accept': '.pdf' forces the file browser to only show PDFs
            'cv_file': forms.FileInput(attrs={'accept': '.pdf'}),
        }
class ProjectForm(TailwindFormMixin, forms.ModelForm):
    class Meta:
        model = ExpertProject
        fields = ['title', 'role', 'client_name', 'description']
        widgets = {
            'description': forms.Textarea(
                attrs={'rows': 5, 'placeholder': 'Describe the challenge, solution, and impact.'}),
            'client_name': forms.TextInput(attrs={'placeholder': 'e.g. CoreLink Systems (Optional)'}),
        }


class ExperienceForm(TailwindFormMixin, forms.ModelForm):
    class Meta:
        model = ExpertExperience
        fields = ['company_name', 'role_title', 'start_date', 'end_date', 'is_current', 'location_type', 'description']
        widgets = {
            'description': forms.Textarea(attrs={'rows': 3}),
            'start_date': forms.DateInput(attrs={'type': 'date'}),
            'end_date': forms.DateInput(attrs={'type': 'date'}),
        }

    def clean(self):
        """Robust validation to ensure timeline logic."""
        cleaned_data = super().clean()
        start = cleaned_data.get('start_date')
        end = cleaned_data.get('end_date')
        is_current = cleaned_data.get('is_current')

        if not is_current and end and start and end < start:
            self.add_error('end_date', _("End date cannot be before start date."))

        if is_current:
            cleaned_data['end_date'] = None  # Ensure current jobs have no end date

        return cleaned_data


class ExpertCredentialForm(TailwindFormMixin, forms.ModelForm):
    class Meta:
        model = ExpertCredential
        fields = ['institution', 'degree_title', 'year', 'verification_file']
        widgets = {
            'year': forms.NumberInput(attrs={'placeholder': 'e.g. 2024'}),
        }


class JobPreferenceForm(TailwindFormMixin, forms.ModelForm):
    class Meta:
        model = JobPreference
        fields = ['role_title', 'work_arrangement', 'commitment_type', 'description']
        widgets = {
            'work_arrangement': forms.TextInput(attrs={'placeholder': 'e.g. Remote / Hybrid'}),
            'commitment_type': forms.TextInput(attrs={'placeholder': 'e.g. Contract / Full-Time'}),
            'description': forms.Textarea(attrs={'rows': 2, 'placeholder': 'What are you looking for?'}),
        }


class ExpertThoughtForm(TailwindFormMixin, forms.ModelForm):
    class Meta:
        model = ExpertThought
        fields = ['title', 'content', 'visibility']
        widgets = {
            'content': forms.Textarea(attrs={
                'rows': 5,
                'placeholder': 'Write your update (Markdown supported)...'
            }),
            'visibility': forms.Select(),
        }


# ==============================================================================
# 4. VISIONARY DASHBOARD ENTITY FORMS
# ==============================================================================

class LearningTargetForm(TailwindFormMixin, forms.ModelForm):
    class Meta:
        model = LearningTarget
        fields = ['skill_name', 'status', 'learning_motivation']

        widgets = {
            'learning_motivation': forms.Textarea(attrs={
                'rows': 3,
                'placeholder': 'Why is this skill important to you?'
            }),
            # STYLING:
            # 1. 'bg-white': Bright background to stand out
            # 2. 'border-2': Thicker border than normal
            # 3. 'border-indigo-100': Colored border hints at interactivity
            # 4. REMOVED 'appearance-none': This brings back the standard loud dropdown arrow
            'status': forms.Select(attrs={
                'class': 'w-full px-4 py-3 rounded-xl bg-white border-2 border-indigo-200 text-slate-800 font-extrabold focus:outline-none focus:border-indigo-600 focus:ring-4 focus:ring-indigo-500/10 transition-all cursor-pointer'
            }),
        }

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)

        # LOGIC:
        # 1. Set the empty label to a clear instruction
        self.fields['status'].empty_label = "👇 CLICK TO SELECT STATUS"

        # 2. If this is a new entry (Add), force the value to None so they MUST choose
        if not self.instance.pk:
            self.initial['status'] = None

class GrowthLogForm(TailwindFormMixin, forms.ModelForm):
    class Meta:
        model = GrowthLog
        fields = ['title', 'narrative']
        widgets = {
            'narrative': forms.Textarea(attrs={'rows': 4, 'placeholder': 'What did you learn today?'}),
        }


class VisionBlockForm(TailwindFormMixin, forms.ModelForm):
    class Meta:
        model = VisionBlock
        fields = ['title', 'content', 'order']
        widgets = {
            'content': forms.Textarea(attrs={'rows': 6}),
        }


# ==============================================================================
# 5. FOUNDER DASHBOARD ENTITY FORMS
# ==============================================================================

class CompanyServiceForm(TailwindFormMixin, forms.ModelForm):
    class Meta:
        model = CompanyService
        fields = ['name', 'description', 'is_active']
        widgets = {
            'description': forms.Textarea(attrs={'rows': 4}),
        }


class CompanyMilestoneForm(TailwindFormMixin, forms.ModelForm):
    class Meta:
        model = CompanyMilestone
        fields = ['year', 'title', 'description']
        widgets = {
            'description': forms.Textarea(attrs={'rows': 3}),
            'year': forms.NumberInput(attrs={'placeholder': 'YYYY'}),
        }

    def clean_year(self):
        year = self.cleaned_data.get('year')
        current_year = timezone.now().year
        if year and (year < 1900 or year > current_year + 10):
            raise ValidationError(_("Please enter a valid year."))
        return year


# ==============================================================================
# 6. GALLERY / MEDIA FORMS
# ==============================================================================

class ProjectGalleryImageForm(TailwindFormMixin, forms.ModelForm):
    class Meta:
        model = ProjectGalleryImage
        fields = ['image', 'caption']
        widgets = {
            'caption': forms.TextInput(attrs={'placeholder': 'Image Caption'}),
            'image': forms.FileInput(),
        }


class ServiceGalleryImageForm(TailwindFormMixin, forms.ModelForm):
    class Meta:
        model = ServiceGalleryImage
        fields = ['image', 'caption']
        widgets = {
            'caption': forms.TextInput(attrs={'placeholder': 'Image Caption'}),
            'image': forms.FileInput(),
        }