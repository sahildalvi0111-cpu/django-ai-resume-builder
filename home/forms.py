from django import forms
from django.contrib.auth.forms import UserCreationForm
from django.contrib.auth.models import User
from .models import Resume, Profile


class ResumeForm(forms.ModelForm):
    class Meta:
        model = Resume
        fields = [
            'name',
            'job_title',
            'email',
            'phone',
            'address',
            'linkedin_url',
            'github_url',
            'summary',
            'languages',
            'photo',
            'template',
            'accent_color',
        ]
        widgets = {
            'name': forms.TextInput(attrs={'class': 'form-control', 'placeholder': 'Sahil Dalavi'}),
            'job_title': forms.TextInput(attrs={'class': 'form-control', 'placeholder': 'Python & Django Developer'}),
            'email': forms.EmailInput(attrs={'class': 'form-control', 'placeholder': 'you@example.com'}),
            'phone': forms.TextInput(attrs={'class': 'form-control', 'placeholder': '+91 9876543210'}),
            'address': forms.TextInput(attrs={'class': 'form-control', 'placeholder': 'Mumbai, Maharashtra'}),
            'linkedin_url': forms.URLInput(attrs={'class': 'form-control', 'placeholder': 'https://linkedin.com/in/username'}),
            'github_url': forms.URLInput(attrs={'class': 'form-control', 'placeholder': 'https://github.com/username'}),
            'summary': forms.Textarea(attrs={'class': 'form-control', 'rows': 4, 'placeholder': 'Write a brief professional summary or click Generate AI Summary...'}),
            'languages': forms.TextInput(attrs={'class': 'form-control', 'placeholder': 'English, Hindi, Marathi'}),
            'template': forms.Select(attrs={'class': 'form-select'}),
            'accent_color': forms.TextInput(attrs={'type': 'color', 'class': 'form-control form-control-color'}),
        }

class RegisterForm(UserCreationForm):
    class Meta:
        model = User
        fields = ["username", "email"]

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        for field in self.fields.values():
            field.widget.attrs.update({"class": "form-control"})


class ProfileForm(forms.ModelForm):
    class Meta:
        model = Profile
        fields = ["name", "bio", "photo"]
        widgets = {
            "name": forms.TextInput(attrs={"class": "form-control"}),
            "bio": forms.Textarea(attrs={"class": "form-control", "rows": 4}),
            "photo": forms.FileInput(attrs={"class": "form-control"}),
        }
