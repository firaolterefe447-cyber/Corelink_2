from django import forms
from .models import TeamFormationRequest, SupportRequest


# Re-using the mixin logic (or import it from accounts.forms if you prefer)
class TailwindFormMixin:
    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        input_css = "w-full px-4 py-2.5 bg-slate-50 border border-slate-200 rounded-lg focus:bg-white focus:ring-2 focus:ring-slate-900 focus:border-transparent outline-none transition-all text-sm font-semibold text-slate-800 placeholder-slate-400"
        textarea_css = "w-full px-4 py-3 bg-slate-50 border border-slate-200 rounded-lg focus:bg-white focus:ring-2 focus:ring-slate-900 focus:border-transparent outline-none transition-all text-sm text-slate-600 leading-relaxed resize-none"
        select_css = "w-full px-4 py-2.5 bg-slate-50 border border-slate-200 rounded-lg focus:bg-white focus:ring-2 focus:ring-slate-900 outline-none text-sm font-bold text-slate-700 cursor-pointer"

        for field_name, field in self.fields.items():
            w = field.widget
            if isinstance(w, (forms.TextInput, forms.URLInput)):
                w.attrs['class'] = input_css
            elif isinstance(w, forms.Textarea):
                w.attrs['class'] = textarea_css
            elif isinstance(w, forms.Select):
                w.attrs['class'] = select_css


class TeamFormationForm(TailwindFormMixin, forms.ModelForm):
    class Meta:
        model = TeamFormationRequest
        fields = ['objective_narrative', 'composition_narrative']
        widgets = {
            'objective_narrative': forms.Textarea(
                attrs={'rows': 4, 'placeholder': 'What is the mission? What problem are you solving?'}),
            'composition_narrative': forms.Textarea(
                attrs={'rows': 4, 'placeholder': 'Who do you need? (e.g., 1 Backend Dev, 1 Marketer)'}),
        }


class SupportRequestForm(TailwindFormMixin, forms.ModelForm):
    class Meta:
        model = SupportRequest
        fields = ['request_type', 'personal_narrative', 'preference_narrative']
        widgets = {
            'personal_narrative': forms.Textarea(
                attrs={'rows': 4, 'placeholder': 'Why are you applying for this support?'}),
            'preference_narrative': forms.Textarea(
                attrs={'rows': 4, 'placeholder': 'Describe the kind of mentor/family you are looking for.'}),
        }