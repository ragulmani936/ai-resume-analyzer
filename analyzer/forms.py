from django import forms
from .models import ResumeUpload


class ResumeUploadForm(forms.ModelForm):
    class Meta:
        model = ResumeUpload
        fields = ['name', 'email', 'target_role', 'resume_file']

        widgets = {
            'name': forms.TextInput(attrs={
                'class': 'form-control',
                'placeholder': 'Enter your full name'
            }),
            'email': forms.EmailInput(attrs={
                'class': 'form-control',
                'placeholder': 'Enter your email address'
            }),
            'target_role': forms.Select(attrs={
                'class': 'form-select'
            }),
            'resume_file': forms.ClearableFileInput(attrs={
                'class': 'form-control'
            }),
        }