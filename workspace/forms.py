from django import forms
from .models import TeamFormationRequest, SupportRequest

class TeamRequestForm(forms.ModelForm):
    class Meta:
        model = TeamFormationRequest
        fields = ['objective_narrative', 'composition_narrative']
        widgets = {
            'objective_narrative': forms.Textarea(attrs={'class': 'form-control', 'rows': 4, 'placeholder': 'Describe the goal of your new team...'}),
            'composition_narrative': forms.Textarea(attrs={'class': 'form-control', 'rows': 4, 'placeholder': 'Who do you need? (e.g., Developers, Designers...)'}),
        }

class SupportRequestForm(forms.ModelForm):
    class Meta:
        model = SupportRequest
        fields = ['request_type', 'personal_narrative', 'preference_narrative']
        widgets = {
            'request_type': forms.Select(attrs={'class': 'form-control'}),
            'personal_narrative': forms.Textarea(attrs={'class': 'form-control', 'rows': 4, 'placeholder': 'Tell us about your situation...'}),
            'preference_narrative': forms.Textarea(attrs={'class': 'form-control', 'rows': 4, 'placeholder': 'Do you have specific preferences for a mentor?'}),
        }