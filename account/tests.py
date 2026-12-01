from django.test import TestCase
from django.contrib.auth import get_user_model
from django.urls import reverse
import datetime

User = get_user_model()

class UserAccountTests(TestCase):
    def test_create_employee_user(self):
        """Test creating a regular user with employee role."""
        email = "employee@example.com"
        password = "password123"
        user = User.objects.create_user(
            email=email,
            password=password,
            role="employee",
            gender="M",
            first_name="John",
            last_name="Doe"
        )
        self.assertEqual(user.email, email)
        self.assertEqual(user.role, "employee")
        self.assertEqual(user.gender, "M")
        self.assertTrue(user.is_active)
        self.assertFalse(user.is_staff)
        self.assertFalse(user.is_superuser)
        self.assertEqual(user.get_full_name(), "John Doe")
        self.assertEqual(str(user), email)

    def test_create_employer_user(self):
        """Test creating a user with employer role."""
        email = "employer@example.com"
        password = "password123"
        user = User.objects.create_user(
            email=email,
            password=password,
            role="employer",
            gender="F",
            first_name="Jane",
            last_name="Smith"
        )
        self.assertEqual(user.email, email)
        self.assertEqual(user.role, "employer")
        self.assertEqual(user.gender, "F")
        self.assertTrue(user.is_active)
        self.assertFalse(user.is_staff)
        self.assertFalse(user.is_superuser)
        self.assertEqual(user.get_full_name(), "Jane Smith")

    def test_create_superuser(self):
        """Test creating a superuser."""
        email = "admin@example.com"
        password = "adminpassword"
        admin_user = User.objects.create_superuser(
            email=email,
            password=password
        )
        self.assertEqual(admin_user.email, email)
        self.assertTrue(admin_user.is_active)
        self.assertTrue(admin_user.is_staff)
        self.assertTrue(admin_user.is_superuser)


class AdminPanelTests(TestCase):
    def setUp(self):
        from jobapp.models import Category, Job

        self.admin = User.objects.create_superuser(
            email="admin-panel@example.com",
            password="admin-password",
            role="employee",
            gender="M",
        )
        self.employee = User.objects.create_user(
            email="candidate@example.com",
            password="candidate-password",
            role="employee",
            gender="F",
            first_name="Casey",
            last_name="Candidate",
            skills="Python, Django",
            education="BSc Computer Science",
            experience="Backend developer",
            cv_projects=[{"title": "Portfolio", "description": "A sample project"}],
            cv_certificates=["Django Certificate"],
        )
        self.employer = User.objects.create_user(
            email="company@example.com",
            password="employer-password",
            role="employer",
            first_name="Example Company",
        )
        category = Category.objects.create(name="Engineering")
        self.job = Job.objects.create(
            user=self.employer,
            title="Python Engineer",
            description="Build useful software.",
            location="Remote",
            job_type="1",
            category=category,
            company_name="Example Company",
            url="https://example.com",
            last_date=datetime.date.today() + datetime.timedelta(days=30),
            is_published=False,
        )
        self.client.force_login(self.admin)

    def test_employee_detail_includes_qualifications_and_cv_sections(self):
        response = self.client.get(
            reverse("admin_panel:user_detail", kwargs={"user_id": self.employee.id})
        )

        self.assertEqual(response.status_code, 200)
        self.assertContains(response, "BSc Computer Science")
        self.assertContains(response, "Python, Django")
        self.assertContains(response, "Portfolio")
        self.assertContains(response, "Django Certificate")

    def test_employer_jobs_are_searchable_and_counted(self):
        response = self.client.get(
            reverse("admin_panel:employers"), {"q": "Python Engineer"}
        )

        self.assertEqual(response.status_code, 200)
        self.assertContains(response, "Example Company")
        self.assertContains(response, "Python Engineer")
        self.assertContains(response, "1")

    def test_admin_changes_require_post(self):
        toggle_url = reverse(
            "admin_panel:toggle_user", kwargs={"user_id": self.employee.id}
        )
        self.assertEqual(self.client.get(toggle_url).status_code, 405)
        self.assertTrue(self.employee.is_active)

        response = self.client.post(toggle_url)
        self.employee.refresh_from_db()
        self.assertEqual(response.status_code, 302)
        self.assertFalse(self.employee.is_active)

        approve_url = reverse(
            "admin_panel:job_approve", kwargs={"job_id": self.job.id}
        )
        self.assertEqual(self.client.get(approve_url).status_code, 405)
        self.client.post(approve_url)
        self.job.refresh_from_db()
        self.assertTrue(self.job.is_published)

    def test_non_admin_cannot_access_admin_panel(self):
        self.client.force_login(self.employee)

        response = self.client.get(reverse("admin_panel:employees"))

        self.assertEqual(response.status_code, 302)
        self.assertEqual(response.url, reverse("jobapp:home"))


class EmployeeProfileEditTests(TestCase):
    def setUp(self):
        self.employee = User.objects.create_user(
            email="profile-owner@example.com",
            password="candidate-password",
            role="employee",
            gender="M",
        )
        self.other_employee = User.objects.create_user(
            email="other-candidate@example.com",
            password="candidate-password",
            role="employee",
            gender="F",
        )
        self.client.force_login(self.employee)

    def test_employee_can_save_qualification_details(self):
        response = self.client.post(
            reverse("account:edit-profile", kwargs={"id": self.employee.id}),
            {
                "first_name": "Taylor",
                "last_name": "Candidate",
                "gender": "M",
                "bio": "Backend engineer",
                "skills": "Python, Django",
                "education": "BSc Computer Science",
                "experience": "Three years building APIs",
            },
        )

        self.assertEqual(response.status_code, 302)
        self.employee.refresh_from_db()
        self.assertEqual(self.employee.skills, "Python, Django")
        self.assertEqual(self.employee.education, "BSc Computer Science")
        self.assertEqual(self.employee.experience, "Three years building APIs")

    def test_employee_cannot_edit_another_profile(self):
        response = self.client.get(
            reverse("account:edit-profile", kwargs={"id": self.other_employee.id})
        )

        self.assertEqual(response.status_code, 404)
