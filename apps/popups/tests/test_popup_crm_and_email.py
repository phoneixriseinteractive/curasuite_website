"""Lead popup → main CRM leads list (with a source note), and the visitor's offer email."""
from django.contrib.auth import get_user_model
from django.core import mail
from django.test import TestCase
from django.urls import reverse

from apps.crm.models import Lead
from apps.popups.models import PopupChoice


class PopupLeadInCrmTest(TestCase):
    def setUp(self):
        self.hospital = PopupChoice.objects.get(step="organisation", label="Hospital")
        self.pathology = PopupChoice.objects.get(step="organisation", label="Pathology")
        self.multi = PopupChoice.objects.get(step="locations", label="Multiple locations")
        staff = get_user_model().objects.create_user(email="staff@example.com", password="pw-123456!", is_staff=True)
        self.client.force_login(staff)

    def _post(self, organisation=None, **overrides):
        data = {"organisation": (organisation or self.hospital).pk, "locations": self.multi.pk,
                "full_name": "Asha Rao", "email": "asha@example.com", "phone": "9000000002",
                "page_url": "/pricing/"}
        data.update(overrides)
        with self.captureOnCommitCallbacks(execute=True):
            return self.client.post(reverse("popups:submit"), data, HTTP_HX_REQUEST="true")

    def test_lead_has_source_note_and_shows_in_main_leads_list(self):
        self._post()
        lead = Lead.objects.get(email="asha@example.com")
        note = lead.notes.get()
        self.assertIn("Website popup submission", note.content)
        self.assertIn("Organisation: Hospital", note.content)
        self.assertIn("Locations: Multiple locations", note.content)
        self.assertIn("Page: /pricing/", note.content)

        leads = self.client.get(reverse("admin_panel:crm_leads"))
        self.assertContains(leads, "Asha Rao")
        self.assertContains(leads, "Website Popup")
        popup_only = self.client.get(reverse("admin_panel:crm_leads"), {"source": "popup"})
        self.assertContains(popup_only, "Asha Rao")
        self.assertNotContains(self.client.get(reverse("admin_panel:crm_leads"), {"source": "contact_form"}), "Asha Rao")

    def test_returning_visitor_is_found_under_popup_filter(self):
        Lead.objects.create(full_name="Asha Rao", email="asha@example.com", phone="9000000002",
                            source=Lead.Source.CONTACT_FORM)
        self._post()
        lead = Lead.objects.get(email="asha@example.com")
        self.assertEqual(lead.source, Lead.Source.CONTACT_FORM)  # first source kept…
        self.assertEqual(lead.notes.count(), 1)                    # …popup recorded as a note
        self.assertContains(self.client.get(reverse("admin_panel:crm_leads"), {"source": "popup"}), "Asha Rao")

    def test_visitor_gets_offer_email(self):
        self._post()
        self.assertEqual(len(mail.outbox), 1)
        msg = mail.outbox[0]
        self.assertEqual(msg.to, ["asha@example.com"])
        html = msg.alternatives[0][0]
        self.assertIn("Hi Asha Rao", msg.body)
        if self.hospital.offer_title:
            self.assertEqual(msg.subject, self.hospital.offer_title)
            self.assertIn(self.hospital.offer_title, html)
        self.assertIn("/contact/", html)
        self.assertIn("curasuite-logo-white.png", html)

    def test_guide_email_has_absolute_download_link(self):
        self.pathology.offer_type = PopupChoice.OfferType.GUIDE
        self.pathology.resource_url = "/media/guides/lab.pdf"
        self.pathology.save()
        self._post(organisation=self.pathology)
        html = mail.outbox[0].alternatives[0][0]
        self.assertIn("Download the guide", html)
        self.assertRegex(html, r'href="https?://[^"]+/media/guides/lab\.pdf"')

    def test_mail_failure_does_not_break_submission(self):
        with self.settings(EMAIL_BACKEND="apps.popups.tests.test_popup_crm_and_email.BrokenBackend"):
            r = self._post()
        self.assertContains(r, "data-popup-done")
        self.assertTrue(Lead.objects.filter(email="asha@example.com").exists())


class BrokenBackend:
    def __init__(self, *a, **kw):
        pass

    def send_messages(self, messages):
        raise ConnectionError("SMTP down")
