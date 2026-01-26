from django import forms
from .models import AchievementClaim


# 1. Styling Mixin (Keeps it looking like the rest of your app)
class TailwindFormMixin:
    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        input_css = "w-full px-4 py-2.5 bg-slate-50 border border-slate-200 rounded-lg focus:bg-white focus:ring-2 focus:ring-slate-900 outline-none transition-all text-sm font-bold text-slate-800"
        textarea_css = "w-full px-4 py-3 bg-slate-50 border border-slate-200 rounded-lg focus:bg-white focus:ring-2 focus:ring-slate-900 outline-none transition-all text-sm text-slate-600 resize-none"

        for field_name, field in self.fields.items():
            w = field.widget
            if isinstance(w, (forms.TextInput, forms.URLInput)):
                w.attrs['class'] = input_css
            elif isinstance(w, forms.Textarea):
                w.attrs['class'] = textarea_css


# 2. The Form Class
class AchievementClaimForm(TailwindFormMixin, forms.ModelForm):
    class Meta:
        model = AchievementClaim
        fields = ['title', 'description', 'evidence_link', 'evidence_image', 'evidence_file']
        widgets = {
            'title': forms.TextInput(attrs={'placeholder': 'e.g. Completed Google UX Certificate'}),
            'description': forms.Textarea(attrs={'rows': 4, 'placeholder': 'Describe what you achieved...'}),
            'evidence_link': forms.URLInput(attrs={'placeholder': 'https://...'}),
        }