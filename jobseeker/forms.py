from django import forms
from django.contrib.auth import get_user_model
from .models import JobSeekerProfile

User = get_user_model()

class JobSeekerRegisterForm(forms.ModelForm):
    email = forms.EmailField(required=True)
    password = forms.CharField(required=True, widget=forms.PasswordInput)
    confirm_password = forms.CharField(required=True, widget=forms.PasswordInput)
    education = forms.CharField(required=True)

    class Meta:
        model = JobSeekerProfile
        fields = ['name', 'dob', 'skills', 'resume', 'education']
        widgets = {
            'dob': forms.DateInput(attrs={'type': 'date'}),
        }

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        for field in self.fields.values():
            field.required = True
            field.widget.attrs['required'] = 'required'

    # 🔹 Check duplicate email BEFORE saving
    def clean_email(self):
        email = self.cleaned_data.get('email')
        if User.objects.filter(email=email).exists():
            raise forms.ValidationError("This email is already registered. Please login.")
        return email

    # 🔹 Password match validation
    def clean(self):
        cleaned_data = super().clean()
        password = cleaned_data.get("password")
        confirm_password = cleaned_data.get("confirm_password")

        if password and confirm_password and password != confirm_password:
            self.add_error('confirm_password', "Passwords do not match.")

        return cleaned_data

    # 🔹 Resume file type validation
    def clean_resume(self):
        resume = self.cleaned_data.get('resume')
        if resume:
            valid_extensions = ['.pdf', '.doc', '.docx']
            if not any(resume.name.lower().endswith(ext) for ext in valid_extensions):
                raise forms.ValidationError("Resume must be PDF, DOC, or DOCX file.")
        return resume
