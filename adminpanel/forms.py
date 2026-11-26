from django import forms

from accounts.models import CustomUser
from jobseeker.models import JobApplication
from recruiter.models import Job, RecruiterProfile


class JobForm(forms.ModelForm):
    class Meta:
        model = Job
        fields = ["recruiter", "title", "location", "description"]


class ApplicationForm(forms.ModelForm):
    class Meta:
        model = JobApplication
        fields = ["status"]


class RecruiterApprovalForm(forms.Form):
    user_id = forms.IntegerField(widget=forms.HiddenInput)
    approve = forms.BooleanField(required=False)


class UserFilterForm(forms.Form):
    user_type = forms.ChoiceField(
        choices=(("", "All"),) + CustomUser.USER_TYPE,
        required=False,
    )
    approved = forms.ChoiceField(
        choices=(
            ("", "All"),
            ("yes", "Approved"),
            ("no", "Not approved"),
        ),
        required=False,
    )
