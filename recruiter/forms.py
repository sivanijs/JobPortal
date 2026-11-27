from django import forms

from .models import RecruiterProfile


class RecruiterProfileEditForm(forms.ModelForm):
    class Meta:
        model = RecruiterProfile
        fields = ["company_name", "website"]
        widgets = {
            "company_name": forms.TextInput(attrs={"id": "companyName"}),
            "website": forms.URLInput(attrs={"id": "website"}),
        }

    def clean_company_name(self):
        company_name = self.cleaned_data["company_name"].strip()
        if not company_name:
            raise forms.ValidationError("Enter a company name.")
        return company_name
