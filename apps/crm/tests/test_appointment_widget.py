"""CuraSuite — the global Book Demo / Appointment widget's confirmation step."""
from django.core import mail
from django.test import TestCase
from django.urls import reverse

from apps.crm.models import DemoRequest, Lead

FORM = {
    "product": "CuraOS", "full_name": "Test Doctor", "phone": "9000000001",
    "organization": "Test Clinic", "city": "Pune", "specialty": Lead.Specialty.choices[0][0],
}


class AppointmentConfirmationTest(TestCase):
    def post(self, **extra):
        with self.captureOnCommitCallbacks(execute=True):
            return self.client.post(reverse("crm:appointment_widget"), {**FORM, **extra}, HTTP_HX_REQUEST="true")

    def test_confirmation_close_button_uses_alpine3(self):
        resp = self.post()
        self.assertContains(resp, "data-appointment-done")
        # Alpine 3 has no el.__x; the old onclick threw and the modal stayed open.
        self.assertContains(resp, '@click="close()"')
        self.assertNotContains(resp, "__x")
        self.assertEqual(DemoRequest.objects.count(), 1)

    def test_no_close_button_on_landing_pages(self):
        resp = self.post(lp_slug="dentist")
        self.assertContains(resp, "data-appointment-done")
        self.assertNotContains(resp, '@click="close()"')

    def test_widget_restores_blank_form_after_a_booking(self):
        html = self.client.get("/").content.decode()
        self.assertIn('x-data="appointmentWidget()"', html)
        self.assertIn("resetFormIfBooked", html)
        self.assertIn("[data-appointment-done]", html)


class AppointmentConfirmationEmailTest(TestCase):
    def post(self, **extra):
        with self.captureOnCommitCallbacks(execute=True):
            return self.client.post(reverse("crm:appointment_widget"), {**FORM, **extra}, HTTP_HX_REQUEST="true")

    def test_visitor_gets_confirmation_email(self):
        self.post(email="doc@example.com")
        self.assertEqual(len(mail.outbox), 1)
        msg = mail.outbox[0]
        self.assertEqual(msg.to, ["doc@example.com"])
        self.assertEqual(msg.subject, "Your CuraOS demo request is confirmed")
        self.assertIn("Hi Test Doctor", msg.body)
        self.assertIn("9000000001", msg.body)
        html = msg.alternatives[0][0]
        self.assertIn("Test Clinic", html)
        self.assertIn("General Physician", html)

    def test_no_email_when_visitor_left_email_blank(self):
        self.assertContains(self.post(email=""), "data-appointment-done")
        self.assertEqual(len(mail.outbox), 0)


class AppointmentSpecialtyTest(TestCase):
    def post(self, **extra):
        with self.captureOnCommitCallbacks(execute=True):
            return self.client.post(reverse("crm:appointment_widget"), {**FORM, **extra}, HTTP_HX_REQUEST="true")

    def test_specialty_picker_hidden_for_curalabs_in_widget(self):
        html = self.client.get("/").content.decode()
        self.assertIn("x-show=\"selectedProduct !== 'CuraLabs'\"", html)

    def test_curalabs_booking_without_specialty_is_pathology_lab(self):
        resp = self.post(product="CuraLabs", specialty="", email="lab@example.com")
        self.assertContains(resp, "data-appointment-done")
        self.assertEqual(Lead.objects.get(phone="9000000001").specialty, Lead.Specialty.PATHOLOGY_LAB)
        self.assertNotIn("Specialty:", mail.outbox[0].body)

    def test_other_products_still_require_specialty(self):
        for product in ("CuraOS", "CuraCMS"):
            resp = self.post(product=product, specialty="")
            self.assertNotContains(resp, "data-appointment-done")
            self.assertContains(resp, "Please select your specialty.")
        self.assertFalse(Lead.objects.exists())
