from django.test import TestCase
from django.urls import reverse

from accounts.models import CustomUser
from .models import RecruiterProfile


class RecruiterApprovalTests(TestCase):
    def _create_recruiter(self, *, user_approved, profile_approved):
        user = CustomUser.objects.create_user(
            email="recruiter@example.com",
            password="password123",
            user_type="recruiter",
            is_approved=user_approved,
        )
        RecruiterProfile.objects.create(
            user=user,
            company_name="Acme Pvt Ltd",
            website="https://acme.example.com",
            is_approved=profile_approved,
        )
        return user

    def test_approved_recruiter_can_open_post_job_page_even_if_profile_is_not_approved(self):
        user = self._create_recruiter(user_approved=True, profile_approved=False)
        self.client.force_login(user)

        response = self.client.get(reverse("post_job"))

        self.assertEqual(response.status_code, 200)
        self.assertContains(response, "Post a New Job")

    def test_unapproved_recruiter_is_blocked_even_if_profile_is_approved(self):
        user = self._create_recruiter(user_approved=False, profile_approved=True)
        self.client.force_login(user)

        response = self.client.get(reverse("post_job"))

        self.assertEqual(response.status_code, 200)
        self.assertContains(response, "Account Not Approved")
