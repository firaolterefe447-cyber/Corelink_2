from django import forms
from django.utils.translation import gettext_lazy as _

# ==========================================
# 0. MODEL IMPORTS
# ==========================================
from .models import (
    # Expert Models
    ExpertProfile, ExpertHeadline, ExpertSkill, ExpertCredential,
    ExpertProject, ProjectGalleryImage, ExpertExperience, JobPreference, ExpertThought,
    # Visionary Models
    VisionaryProfile, LearningTarget, GrowthLog, VisionBlock,
    # Founder Models
    FounderProfile, CompanyService, ServiceGalleryImage, CompanyMilestone
)


# ==========================================
# 1. TAILWIND STYLING MIXIN
# ==========================================
class TailwindFormMixin:
    """
    Automatically applies professional Tailwind CSS classes to all form widgets.
    Ensures a consistent, modern UI across the entire dashboard.
    """

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)

        # --- CSS CLASSES ---
        # Inputs (Text, Email, URL, Number, Date)
        input_css = (
            "w-full px-4 py-2.5 bg-slate-50 border border-slate-200 rounded-lg "
            "focus:bg-white focus:ring-2 focus:ring-slate-900 focus:border-transparent "
            "outline-none transition-all text-sm font-semibold text-slate-800 placeholder-slate-400"
        )

        # Textareas (Bio, Descriptions)
        textarea_css = (
            "w-full px-4 py-3 bg-slate-50 border border-slate-200 rounded-lg "
            "focus:bg-white focus:ring-2 focus:ring-slate-900 focus:border-transparent "
            "outline-none transition-all text-sm text-slate-600 leading-relaxed resize-none"
        )

        # Select Dropdowns
        select_css = (
            "w-full px-4 py-2.5 bg-slate-50 border border-slate-200 rounded-lg "
            "focus:bg-white focus:ring-2 focus:ring-slate-900 outline-none "
            "text-sm font-bold text-slate-700 cursor-pointer"
        )

        # File Inputs
        file_css = (
            "w-full text-sm text-slate-500 "
            "file:mr-4 file:py-2 file:px-4 "
            "file:rounded-full file:border-0 "
            "file:text-xs file:font-bold "
            "file:bg-slate-100 file:text-slate-700 "
            "hover:file:bg-slate-200 cursor-pointer"
        )

        # Checkboxes
        checkbox_css = (
            "w-5 h-5 text-emerald-600 rounded border-gray-300 "
            "focus:ring-emerald-500 focus:ring-2 cursor-pointer"
        )

        # --- APPLY LOOP ---
        for field_name, field in self.fields.items():
            w = field.widget

            # Map widgets to CSS
            if isinstance(w, (forms.TextInput, forms.URLInput, forms.NumberInput, forms.EmailInput)):
                w.attrs['class'] = input_css

            elif isinstance(w, forms.DateInput):
                w.attrs['class'] = input_css
                # Force browser date picker
                if 'type' not in w.attrs: w.attrs['type'] = 'date'

            elif isinstance(w, forms.Textarea):
                w.attrs['class'] = textarea_css
                # Default row count if not specified in Meta
                if 'rows' not in w.attrs: w.attrs['rows'] = 4

            elif isinstance(w, forms.Select):
                w.attrs['class'] = select_css

            elif isinstance(w, (forms.FileInput, forms.ClearableFileInput)):
                w.attrs['class'] = file_css

            elif isinstance(w, forms.CheckboxInput):
                w.attrs['class'] = checkbox_css


# ==============================================================================
# 2. ONBOARDING & BIO FORMS (Used in submit_application & update_bio)
# ==============================================================================

class ExpertApplicationForm(TailwindFormMixin, forms.ModelForm):
    """Used for Signup AND Bio Update."""
    # Virtual field for signup (handled in view)
    headline = forms.CharField(required=False, widget=forms.TextInput(attrs={'placeholder': 'Professional Title'}))

    class Meta:
        model = ExpertProfile
        fields = ['years_experience', 'location', 'bio_narrative']
        widgets = {
            'bio_narrative': forms.Textarea(attrs={'rows': 6, 'placeholder': 'Tell your professional story...'}),
            'location': forms.TextInput(attrs={'placeholder': 'e.g. Addis Ababa'}),
        }


class VisionaryApplicationForm(TailwindFormMixin, forms.ModelForm):
    class Meta:
        model = VisionaryProfile
        fields = ['institution', 'current_title', 'location', 'bio_narrative']
        widgets = {
            'bio_narrative': forms.Textarea(attrs={'rows': 6, 'placeholder': 'Describe your learning journey...'}),
            'institution': forms.TextInput(attrs={'placeholder': 'University or Self-Taught'}),
        }


class FounderApplicationForm(TailwindFormMixin, forms.ModelForm):
    class Meta:
        model = FounderProfile
        fields = ['company_name', 'founder_name', 'sector', 'location', 'mission_stmt']
        widgets = {
            'mission_stmt': forms.Textarea(attrs={'rows': 6, 'placeholder': 'What is your company mission?'}),
        }


# ==============================================================================
# 3. EXPERT DASHBOARD FORMS (Matches ENTITY_CONFIG)
# ==============================================================================

# --- [CRITICAL FIX] Added ExpertHeadlineForm ---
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
        # Removed 'tags' from this list
        fields = ['title', 'content', 'visibility']
        widgets = {
            'content': forms.Textarea(attrs={
                'rows': 5,
                'class': 'w-full text-sm',
                'placeholder': 'Write your update (Markdown supported)...'
            }),
            'visibility': forms.Select(attrs={
                'class': 'w-full bg-white border border-slate-200 text-slate-700 text-sm rounded-lg focus:ring-blue-500 focus:border-blue-500 block p-2.5'
            }),
            # Removed 'tags' widget configuration
        }


# ==============================================================================
# 4. VISIONARY DASHBOARD FORMS
# ==============================================================================

class LearningTargetForm(TailwindFormMixin, forms.ModelForm):
    class Meta:
        model = LearningTarget
        fields = ['skill_name', 'learning_motivation', 'status']
        widgets = {
            'learning_motivation': forms.Textarea(attrs={'rows': 3, 'placeholder': 'Why do you want to learn this?'}),
        }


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
# 5. FOUNDER DASHBOARD FORMS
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
        }


# ==============================================================================
# 6. GALLERY / MEDIA FORMS
# ==============================================================================

class ProjectGalleryImageForm(TailwindFormMixin, forms.ModelForm):
    class Meta:
        model = ProjectGalleryImage
        fields = ['image', 'caption']
        widgets = {
            'caption': forms.TextInput(attrs={'placeholder': 'Image Caption'}),
        }


class ServiceGalleryImageForm(TailwindFormMixin, forms.ModelForm):
    class Meta:
        model = ServiceGalleryImage
        fields = ['image', 'caption']