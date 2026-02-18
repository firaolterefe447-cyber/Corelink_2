from django import forms
from django.core.exceptions import ValidationError
from django.utils.translation import gettext_lazy as _
from django.utils import timezone
class MultipleFileInput(forms.ClearableFileInput):
    allow_multiple_selected = True
# ==============================================================================
# 0. MODEL IMPORTS
# ==============================================================================
from .models import (
    # Expert Models
    ExpertProfile, ExpertHeadline, ExpertSkill, ExpertCredential,
    ExpertProject, ProjectGalleryImage, ExpertExperience, JobPreference, ExpertThought,
    # Visionary Models
    VisionaryProfile, Certification, Project, ProjectImage,
    LearningTarget, GrowthLog, VisionBlock,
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
        fields = ['years_experience', 'location', 'bio_narrative', 'cv_file']
        widgets = {
            'bio_narrative': forms.Textarea(attrs={'rows': 6, 'placeholder': 'Tell your professional story...'}),
            'location': forms.TextInput(attrs={'placeholder': 'e.g. Addis Ababa'}),
            'cv_file': forms.FileInput(),
        }


class VisionaryBioForm(TailwindFormMixin, forms.ModelForm):
    """
    Updated to reflect the full Table 13: Student Tracking & Professional Identity.
    """
    class Meta:
        model = VisionaryProfile
        fields = [
            'headline',
            'institution',
            'current_title',
            'field_of_interest',
            'location',
            'current_search',
            'right_now',
            'bio_narrative'
        ]
        widgets = {
            'headline': forms.TextInput(attrs={'placeholder': 'e.g. Aspiring Surgeon dedicated to rural healthcare'}),
            'institution': forms.TextInput(attrs={'placeholder': 'University Name or Self-Taught'}),
            'current_title': forms.TextInput(attrs={'placeholder': 'e.g. 3rd Year Computer Science Student'}),
            'field_of_interest': forms.TextInput(attrs={'placeholder': 'e.g. FinTech, Public Health, AI'}),
            'location': forms.TextInput(attrs={'placeholder': 'e.g. Bahir Dar, Ethiopia'}),
            'right_now': forms.TextInput(attrs={'placeholder': 'What are you working on this week?'}),
            'journey_narrative': forms.Textarea(attrs={
                'rows': 5,
                'placeholder': 'Your background: What experiences led you to this field?'
            }),
            'bio_narrative': forms.Textarea(attrs={
                'rows': 5,
                'placeholder': 'Long-term Goal: Who do you intend to become?'
            }),
            'current_search': forms.Select(),
        }


class FounderBioForm(TailwindFormMixin, forms.ModelForm):
    class Meta:
        model = FounderProfile
        fields = ['company_name', 'founder_name', 'sector', 'location', 'operating_since', 'mission_stmt', 'cover_image']
        widgets = {
            'mission_stmt': forms.Textarea(attrs={'rows': 6, 'placeholder': 'What is your company mission?'}),
            'operating_since': forms.NumberInput(attrs={'placeholder': 'YYYY'}),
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
    """
    CRITICAL: This maps to ExpertProject (Table 8).
    Named 'ProjectForm' to maintain compatibility with existing views.
    """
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

from django import forms
from .models import Certification

from django import forms
from .models import Certification


class CertificationForm(TailwindFormMixin, forms.ModelForm):
    """
    Professional Form for Visionary Certification.
    Includes reflection fields to showcase the user's growth.
    """

    class Meta:
        model = Certification
        # Reordered fields to move certificate_link to the bottom
        fields = [
            'name',
            'issuing_organization',
            'issue_date',
            'certificate_file',
            'learning_reflection',
            'key_takeaways',
            'certificate_link'
        ]

        help_texts = {
            'name': 'The full, official title of your certification (e.g., "Full Stack Developer" or "Data Science Professional").',
            'issuing_organization': 'The institution, company, or platform that granted this credential.',
            'issue_date': 'The date this achievement was officially awarded.',
            'certificate_file': 'Upload a digital copy (PDF or Image) of your certificate for your records.',
            'learning_reflection': 'In 3-5 sentences, explain how this learning helped you and what you specifically learned. How did this journey shape your vision and what did it take to finish?',
            'key_takeaways': 'List key skills you gained here (e.g., Python, SQL, Project Management).',
            'certificate_link': 'Optional: Provide a public URL to verify your achievement if you have one.',
        }

        widgets = {
            'name': forms.TextInput(attrs={
                'placeholder': 'e.g. Google Data Analytics Professional Certificate'
            }),
            'issuing_organization': forms.TextInput(attrs={
                'placeholder': 'e.g. Coursera / Google'
            }),
            'issue_date': forms.DateInput(attrs={
                'type': 'date'
            }),
            'learning_reflection': forms.Textarea(attrs={
                'rows': 6,
                'placeholder': (
                    'Explain your journey in 3-5 sentences. '
                    'What specific knowledge did you gain? '
                    'How does this certification support your long-term vision? '
                    'What challenges did you overcome to finish this?'
                )
            }),
            'key_takeaways': forms.TextInput(attrs={
                'placeholder': 'e.g. Data Visualization, SQL, Python'
            }),
            'certificate_link': forms.URLInput(attrs={
                'placeholder': 'https://www.credly.com/...'
            }),
        }

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)

        # Base Tailwind classes for consistent, premium styling
        base_css = (
            'w-full px-4 py-3 rounded-xl bg-white border-2 border-indigo-200 '
            'text-slate-800 focus:outline-none focus:border-indigo-600 '
            'focus:ring-4 focus:ring-indigo-500/10 transition-all'
        )

        for name, field in self.fields.items():
            # Special styling for the file upload input
            if isinstance(field.widget, forms.ClearableFileInput):
                field.widget.attrs['class'] = (
                    'block w-full text-sm text-slate-500 file:mr-4 file:py-2 '
                    'file:px-4 file:rounded-full file:border-0 file:text-sm '
                    'file:font-semibold file:bg-indigo-50 file:text-indigo-700 '
                    'hover:file:bg-indigo-100 cursor-pointer'
                )
            else:
                existing_classes = field.widget.attrs.get('class', '')
                field.widget.attrs['class'] = f"{base_css} {existing_classes}".strip()


from django import forms
from .models import Project

from django import forms
from .models import Project


class VisionaryProjectForm(TailwindFormMixin, forms.ModelForm):
    class Meta:
        model = Project
        fields = ['name', 'problem', 'solution', 'link']

        help_texts = {
            'name': 'The title of your project.',
            'problem': 'Provide a clear description of what this project was and the work you performed.',
            'solution': 'Explain what this project was solving and how your work helped.',
            'link': 'This is very optional. You can leave it blank or add a web address.',
        }

        widgets = {
            'name': forms.TextInput(attrs={'placeholder': 'Project Title'}),
            'problem': forms.Textarea(attrs={'rows': 3, 'placeholder': 'Describe the project...'}),
            'solution': forms.Textarea(attrs={'rows': 3, 'placeholder': 'What was this project solving?'}),
            'link': forms.URLInput(attrs={'placeholder': 'GitHub or Live Link (Optional)'}),
        }

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)

        # Consistent Tailwind UI Base
        base_css = (
            'w-full px-4 py-3 rounded-xl bg-white border-2 border-indigo-200 '
            'text-slate-800 focus:outline-none focus:border-indigo-600 '
            'focus:ring-4 focus:ring-indigo-500/10 transition-all'
        )

        for name, field in self.fields.items():
            existing_classes = field.widget.attrs.get('class', '')
            field.widget.attrs['class'] = f"{base_css} {existing_classes}".strip()

        # Append the gallery notice to the Link help text
        gallery_note = " (Note: You can add an image gallery to this project from your dashboard after saving)."
        self.fields['link'].help_text += gallery_note
from django import forms
from .models import LearningTarget


class LearningTargetForm(TailwindFormMixin, forms.ModelForm):
    class Meta:
        model = LearningTarget
        fields = ['skill_name', 'status', 'progress_bar', 'learning_motivation']

        help_texts = {
            'skill_name': 'The specific title of your craft (e.g., "Full Stack Developer" or "Effective Communication").',
            'status': 'What is your current level of this skill? Select from the dropdown.',
            'progress_bar': 'Evaluate your current skill level of this out of 100.',
            'learning_motivation': 'Why do you want to have this skill and how will it help your vision?',
        }

        widgets = {
            'skill_name': forms.TextInput(attrs={
                'placeholder': 'e.g., Full Stack Developer'
            }),
            'status': forms.Select(attrs={
                'class': 'cursor-pointer font-extrabold'
            }),
            'progress_bar': forms.NumberInput(attrs={
                'min': 0,
                'max': 100,
                'placeholder': '%'
            }),
            'learning_motivation': forms.Textarea(attrs={
                'rows': 3,
                'placeholder':' Explain  in 3-5 sentences. '
            }),
        }

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)

        # Set the custom empty label for the status dropdown
        self.fields['status'].empty_label = "👇 CLICK TO SELECT STATUS"

        # Ensure status starts empty on new entries
        if not self.instance.pk:
            self.initial['status'] = None

        # Base Tailwind classes for a premium UI feel
        base_css = (
            'w-full px-4 py-3 rounded-xl bg-white border-2 border-indigo-200 '
            'text-slate-800 focus:outline-none focus:border-indigo-600 '
            'focus:ring-4 focus:ring-indigo-500/10 transition-all'
        )

        # Automatically apply the base_css to all fields
        for field_name, field in self.fields.items():
            existing_classes = field.widget.attrs.get('class', '')
            field.widget.attrs['class'] = f"{base_css} {existing_classes}".strip()


class GrowthLogForm(TailwindFormMixin, forms.ModelForm):
    """
    Updated for Growth Log with Photo and Category support.
    Focuses on simple, direct reflection.
    """

    class Meta:
        model = GrowthLog
        fields = ['category', 'title', 'narrative', 'daily_photo']

        help_texts = {
            'category': 'Choose the best group for this entry.',
            'title': 'Enter a short name for today\'s progress.',
            'narrative': 'Write 3 to 5 sentences about what you learned today and how it helped you.',
            'daily_photo': 'Optional. Upload a picture that shows your work or a moment from your day.',
        }

        widgets = {
            'category': forms.Select(),
            'title': forms.TextInput(attrs={
                'placeholder': 'e.g. Completed Project Phase 1'
            }),
            'narrative': forms.Textarea(attrs={
                'rows': 4,
                'placeholder': 'Explain what you learned and how it helped you in 3 to 5 sentences.'
            }),
            'daily_photo': forms.FileInput(),
        }

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)

        # Consistent Tailwind UI Base
        base_css = (
            'w-full px-4 py-3 rounded-xl bg-white border-2 border-indigo-200 '
            'text-slate-800 focus:outline-none focus:border-indigo-600 '
            'focus:ring-4 focus:ring-indigo-500/10 transition-all'
        )

        for name, field in self.fields.items():
            if isinstance(field.widget, forms.FileInput):
                field.widget.attrs['class'] = (
                    'block w-full text-sm text-slate-500 file:mr-4 file:py-2 '
                    'file:px-4 file:rounded-full file:border-0 file:text-sm '
                    'file:font-semibold file:bg-indigo-50 file:text-indigo-700 '
                    'hover:file:bg-indigo-100 cursor-pointer'
                )
            else:
                existing_classes = field.widget.attrs.get('class', '')
                field.widget.attrs['class'] = f"{base_css} {existing_classes}".strip()
class VisionBlockForm(TailwindFormMixin, forms.ModelForm):
    """
    Form for crafting Vision Blocks—the building blocks of your
    personal manifesto and long-term objectives.
    """

    class Meta:
        model = VisionBlock
        fields = ['title', 'content', 'order']

        help_texts = {
            'title': 'Give this vision a name ,a headline that captures your core purpose or future goals.',
            'content': 'Your manifesto or detailed essay. Use this space to explain your vision in depth.',
            'order': 'The numerical position of this block on your page (e.g., 1 for the top, 2 for below that).',
        }

        widgets = {
            'title': forms.TextInput(attrs={
                'placeholder': 'e.g. My Core Philosophy'
            }),
            'content': forms.Textarea(attrs={
                'rows': 6,
                'placeholder': 'Write your manifesto or essay...'
            }),
            'order': forms.NumberInput(attrs={
                'placeholder': '1'
            }),
        }

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)

        # Consistent Tailwind UI Base
        base_css = (
            'w-full px-4 py-3 rounded-xl bg-white border-2 border-indigo-200 '
            'text-slate-800 focus:outline-none focus:border-indigo-600 '
            'focus:ring-4 focus:ring-indigo-500/10 transition-all'
        )

        for name, field in self.fields.items():
            existing_classes = field.widget.attrs.get('class', '')
            field.widget.attrs['class'] = f"{base_css} {existing_classes}".strip()

# ==============================================================================
# 5. FOUNDER DASHBOARD ENTITY FORMS
# ==============================================================================

from django import forms
from .models import (
    FounderProfile, CompanyService, ServiceGalleryImage,
    CompanyNews, NewsGalleryImage
)


# --- 1. UTILITY: MULTI-FILE UPLOAD WIDGET ---
class MultipleFileInput(forms.ClearableFileInput):
    allow_multiple_selected = True


# --- 2. SETTINGS FORMS ---
class FounderBioForm(forms.ModelForm):
    class Meta:
        model = FounderProfile
        # I added 'logo' to the end of this list
        fields = ['company_name', 'founder_name', 'sector', 'location', 'operating_since', 'mission_stmt',
                  'cover_image', 'logo']

        widgets = {
            'logo': forms.FileInput(attrs={
                'class': 'block w-full text-sm text-slate-500 file:mr-4 file:py-2 file:px-4 file:rounded-full file:border-0 file:text-sm file:font-bold file:bg-slate-100 file:text-slate-700 hover:file:bg-slate-200 cursor-pointer',
                'accept': 'image/*'
            }),
            'company_name': forms.TextInput(
                attrs={'class': 'w-full px-4 py-3 rounded-xl bg-slate-50 border border-slate-200 font-bold'}
            ),
            'founder_name': forms.TextInput(
                attrs={'class': 'w-full px-4 py-3 rounded-xl bg-slate-50 border border-slate-200 font-bold'}
            ),
            'sector': forms.TextInput(
                attrs={'class': 'w-full px-4 py-3 rounded-xl bg-slate-50 border border-slate-200 font-bold'}
            ),
            'location': forms.TextInput(
                attrs={'class': 'w-full px-4 py-3 rounded-xl bg-slate-50 border border-slate-200 font-bold'}
            ),
            'operating_since': forms.NumberInput(
                attrs={
                    'class': 'w-full px-4 py-3 rounded-xl bg-slate-50 border border-slate-200 font-bold',
                    'placeholder': 'YYYY'
                }
            ),
            'mission_stmt': forms.Textarea(
                attrs={
                    'class': 'w-full px-4 py-3 rounded-xl bg-slate-50 border border-slate-200 font-medium',
                    'rows': 4
                }
            ),
            'cover_image': forms.FileInput(attrs={
                'class': 'block w-full text-sm text-slate-500 file:mr-4 file:py-2 file:px-4 file:rounded-full file:border-0 file:text-sm file:font-bold file:bg-blue-50 file:text-blue-700 hover:file:bg-blue-100 cursor-pointer',
                'accept': 'image/*'
            }),
        }
class FounderStatusForm(forms.ModelForm):
    class Meta:
        model = FounderProfile
        fields = ['is_hiring', 'looking_for']
        widgets = {
            'looking_for': forms.Select(
                attrs={'class': 'w-full px-4 py-3 rounded-xl bg-slate-50 border border-slate-200 font-bold'}),
            'is_hiring': forms.CheckboxInput(
                attrs={'class': 'w-5 h-5 text-blue-600 rounded focus:ring-blue-500 border-gray-300'}),
        }


# --- 3. SERVICE FORM (With Gallery Logic) ---
class CompanyServiceForm(forms.ModelForm):
    class Meta:
        model = CompanyService
        fields = ['name', 'description', 'is_active']
        widgets = {
            'name': forms.TextInput(
                attrs={'class': 'w-full px-4 py-3 rounded-xl bg-slate-50 border border-slate-200 font-bold text-lg'}),
            'description': forms.Textarea(
                attrs={'class': 'w-full px-4 py-3 rounded-xl bg-slate-50 border border-slate-200 font-medium',
                       'rows': 5}),
            'is_active': forms.CheckboxInput(
                attrs={'class': 'w-5 h-5 text-blue-600 rounded focus:ring-blue-500 border-gray-300'}),
        }

    # Extra field for handling multiple images at once
    gallery_images = forms.FileField(
        required=False,
        # This widget is crucial for "As many as they can"
        widget=MultipleFileInput(attrs={
            'class': 'hidden',
            'accept': 'image/*',
            'multiple': True  # <--- CRITICAL
        }),
        label="Add Gallery Images"
    )
class CompanyMilestoneForm(forms.ModelForm):
    class Meta:
        model = CompanyMilestone
        fields = ['year', 'title', 'description']
        widgets = {
            'year': forms.NumberInput(attrs={'class': 'w-full px-4 py-3 rounded-xl bg-slate-50 border border-slate-200 font-bold', 'placeholder': 'YYYY'}),
            'title': forms.TextInput(attrs={'class': 'w-full px-4 py-3 rounded-xl bg-slate-50 border border-slate-200 font-bold', 'placeholder': 'e.g. Series A Funding'}),
            'description': forms.Textarea(attrs={'class': 'w-full px-4 py-3 rounded-xl bg-slate-50 border border-slate-200 font-medium', 'rows': 3, 'placeholder': 'What happened?'}),
        }

# --- 4. NEWS FORM (With Gallery Logic) ---
class CompanyNewsForm(forms.ModelForm):
    class Meta:
        model = CompanyNews
        fields = ['title', 'excerpt', 'content', 'cover_image', 'is_published']
        widgets = {
            'title': forms.TextInput(attrs={
                'class': 'w-full px-4 py-3 rounded-xl bg-slate-50 border border-slate-200 font-black text-xl placeholder-slate-400'}),
            'excerpt': forms.Textarea(
                attrs={'class': 'w-full px-4 py-3 rounded-xl bg-slate-50 border border-slate-200 font-medium',
                       'rows': 2, 'placeholder': 'Short summary...'}),
            'content': forms.Textarea(
                attrs={'class': 'w-full px-4 py-3 rounded-xl bg-slate-50 border border-slate-200 font-medium',
                       'rows': 10}),
            'cover_image': forms.FileInput(attrs={
                'class': 'block w-full text-sm text-slate-500 file:mr-4 file:py-2 file:px-4 file:rounded-full file:border-0 file:text-sm file:font-bold file:bg-purple-50 file:text-purple-700 hover:file:bg-purple-100'}),
            'is_published': forms.CheckboxInput(
                attrs={'class': 'w-5 h-5 text-purple-600 rounded focus:ring-purple-500 border-gray-300'}),
        }

    gallery_images = forms.FileField(
        required=False,
        widget=MultipleFileInput(attrs={
            'class': 'hidden',
            'accept': 'image/*',
            'multiple': True  # <--- CRITICAL
        }),
        label="Add Event Photos"
    )

# ==============================================================================
# 6. GALLERY / MEDIA FORMS
# ==============================================================================

class ProjectGalleryImageForm(TailwindFormMixin, forms.ModelForm):
    """
    For ExpertProject Gallery.
    """
    class Meta:
        model = ProjectGalleryImage
        fields = ['image', 'caption']
        widgets = {
            'caption': forms.TextInput(attrs={'placeholder': 'Image Caption'}),
            'image': forms.FileInput(),
        }


class VisionaryProjectImageForm(TailwindFormMixin, forms.ModelForm):
    """
    For Visionary Project Gallery (ProjectImage).
    """
    class Meta:
        model = ProjectImage
        fields = ['file', 'caption']
        widgets = {
            'caption': forms.TextInput(attrs={'placeholder': 'Screenshot Caption'}),
            'file': forms.FileInput(),
        }




class FounderStatusForm(forms.ModelForm):
    class Meta:
        model = FounderProfile
        fields = ['is_hiring', 'looking_for']
        widgets = {
            'is_hiring': forms.CheckboxInput(attrs={'class': 'w-5 h-5 rounded border-slate-300 text-blue-600 focus:ring-blue-500'}),
            'looking_for': forms.Select(attrs={'class': 'w-full bg-slate-50 border border-slate-200 rounded-xl p-3 text-sm focus:ring-2 focus:ring-blue-500 outline-none'}),
        }
from accounts.models import UniversalSocialLink, UniversalContactMethod

class SocialLinkForm(forms.ModelForm):
    class Meta:
        model = UniversalSocialLink
        fields = ['platform_name', 'url', 'icon_slug']
        widgets = {
            'platform_name': forms.TextInput(attrs={'class': 'w-full px-4 py-3 rounded-xl bg-slate-50 border border-slate-200 font-bold', 'placeholder': 'e.g. LinkedIn'}),
            'url': forms.URLInput(attrs={'class': 'w-full px-4 py-3 rounded-xl bg-slate-50 border border-slate-200 font-medium', 'placeholder': 'https://...'}),
            'icon_slug': forms.TextInput(attrs={'class': 'hidden'}), # Hidden, or handle via JS selection
        }

class ContactMethodForm(forms.ModelForm):
    class Meta:
        model = UniversalContactMethod
        fields = ['type', 'value']
        widgets = {
            'type': forms.TextInput(attrs={'class': 'w-full px-4 py-3 rounded-xl bg-slate-50 border border-slate-200 font-bold', 'placeholder': 'e.g. WhatsApp / Office Phone'}),
            'value': forms.TextInput(attrs={'class': 'w-full px-4 py-3 rounded-xl bg-slate-50 border border-slate-200 font-medium', 'placeholder': '+251...'}),
        }