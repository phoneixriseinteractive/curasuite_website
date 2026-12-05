"""Lead popup: rendering rules, submission → CRM lead, and the admin module."""
from django.contrib.auth import get_user_model
from django.test import TestCase
from django.urls import reverse

from apps.crm.models import Lead
from apps.popups.models import LeadPopup, PopupChoice, PopupSubmission
from apps.popups.selectors import get_popup_for_path


class PopupSelectorTest(TestCase):
    def test_seeded_defaults_render_on_regular_pages(self):
        data = get_popup_for_path("/pricing/")
        self.assertIsNotNone(data)
        self.assertEqual([c.label for c in data["organisations"]], ["Hospital", "Clinic", "Pathology"])
        self.assertEqual(len(data["locations"]), 2)

    def test_hidden_on_blog_and_contact(self):
        self.assertIsNone(get_popup_for_path("/blog/"))
        self.assertIsNone(get_popup_for_path("/blog/some-post/"))
        self.assertIsNone(get_popup_for_path("/contact/"))

    def test_hidden_when_disabled(self):
        popup = LeadPopup.load()
        popup.is_enabled = False
        popup.save()
        self.assertIsNone(get_popup_for_path("/"))

    def test_hidden_without_active_location_options(self):
        PopupChoice.objects.filter(step=PopupChoice.Step.LOCATIONS).update(is_active=False)
        self.assertIsNone(get_popup_for_path("/"))


class PopupSubmitTest(TestCase):
    def setUp(self):
        self.hospital = PopupChoice.objects.get(step="organisation", label="Hospital")
        self.pathology = PopupChoice.objects.get(step="organisation", label="Pathology")
        self.multi = PopupChoice.objects.get(step="locations", label="Multiple locations")

    def _post(self, **overrides):
        data = {"organisation": self.hospital.pk, "locations": self.multi.pk, "full_name": "Asha Rao",
                "email": "Asha@Example.com", "phone": "+91 98765 43210", "page_url": "/pricing/"}
        data.update(overrides)
        return self.client.post(reverse("popups:submit"), data, HTTP_HX_REQUEST="true")

    def test_valid_submission_creates_submission_and_lead(self):
        r = self._post()
        self.assertEqual(r.status_code, 200)
        self.assertContains(r, "data-popup-done")
        sub = PopupSubmission.objects.get()
        self.assertEqual((sub.organisation_label, sub.locations_label), ("Hospital", "Multiple locations"))
        self.assertEqual(sub.email, "asha@example.com")
        lead = sub.lead
        self.assertEqual(lead.source, Lead.Source.POPUP)
        self.assertEqual(lead.business_type, "hospital")
        self.assertEqual(lead.product_interest, "CuraOS")

    def test_guide_choice_shows_download_link_when_configured(self):
        self.pathology.resource_url = "/media/guides/lab.pdf"
        self.pathology.save()
        r = self._post(organisation=self.pathology.pk)
        self.assertContains(r, "/media/guides/lab.pdf")
        self.assertEqual(PopupSubmission.objects.get().lead.business_type, "pathology_lab")

    def test_invalid_phone_rerenders_fields_with_error(self):
        r = self._post(phone="12345")
        self.assertEqual(r.status_code, 200)
        self.assertContains(r, "valid phone number")
        self.assertNotContains(r, "data-popup-done")
        self.assertFalse(PopupSubmission.objects.exists())

    def test_inactive_or_wrong_step_choice_rejected(self):
        self.assertEqual(self._post(organisation=self.multi.pk).status_code, 200)
        self.hospital.is_active = False
        self.hospital.save()
        self._post()
        self.assertFalse(PopupSubmission.objects.exists())


class PopupPageRenderTest(TestCase):
    def test_tag_renders_markup_only_where_allowed(self):
        from django.template import Context, Template
        from django.test import RequestFactory

        tpl = Template("{% load popup_tags %}{% lead_popup %}")
        for path, expected in [("/about/", True), ("/blog/", False), ("/contact/", False)]:
            html = tpl.render(Context({"request": RequestFactory().get(path)}))
            self.assertEqual("leadPopup(" in html, expected, path)


class PopupAdminTest(TestCase):
    def setUp(self):
        user = get_user_model().objects.create_user(email="staff@example.com", password="pw-123456!", is_staff=True)
        self.client.force_login(user)

    def test_settings_page_and_save(self):
        self.assertEqual(self.client.get(reverse("admin_panel:popup_settings")).status_code, 200)
        self.client.post(reverse("admin_panel:popup_settings"), {
            "action": "save_settings", "delay_seconds": "15", "reshow_after_days": "3",
            "step1_question": "Who are you?", "step2_question": "Branches?", "excluded_paths": "/blog/",
        })
        popup = LeadPopup.load()
        self.assertFalse(popup.is_enabled)  # checkbox omitted → off
        self.assertEqual((popup.delay_seconds, popup.step1_question), (15, "Who are you?"))

    def test_create_and_edit_choice(self):
        self.client.post(reverse("admin_panel:popup_choice_create") + "?step=organisation", {
            "step": "organisation", "label": "Diagnostic centre", "icon": "scan", "is_active": "on",
            "offer_type": "guide", "offer_title": "Free imaging guide", "lead_business_type": "diagnostic",
        })
        choice = PopupChoice.objects.get(label="Diagnostic centre")
        self.assertEqual(choice.offer_type, "guide")
        r = self.client.get(reverse("admin_panel:popup_choice_edit", args=[choice.pk]))
        self.assertEqual(r.status_code, 200)
        self.assertEqual(self.client.get(reverse("admin_panel:popup_submissions")).status_code, 200)
