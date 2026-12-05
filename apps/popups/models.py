"""
CuraSuite — Lead popup.

A three-step qualification popup shown on the public site:
  1. "Which best describes you?"   → PopupChoice(step=ORGANISATION)  e.g. Hospital / Clinic / Pathology
  2. "How many locations?"          → PopupChoice(step=LOCATIONS)     e.g. Single / Multiple
  3. Name, email, phone             → unlocks the offer configured on the step-1 choice
                                      (an exclusive offer, or a downloadable guide)

Everything is editable in /manage/ → Lead Popup. Each submission is stored as a
PopupSubmission and also captured as a CRM Lead (source = "popup").
"""

from django.db import models
from django.utils.translation import gettext_lazy as _

from apps.core.models import TimeStampedModel, UUIDModel

DEFAULT_EXCLUDED_PATHS = "/blog/\n/contact/"


class LeadPopup(models.Model):
    """Singleton (pk=1) holding the popup's on/off switch, timing and question text."""

    is_enabled = models.BooleanField(default=True, verbose_name=_("Show popup on the website"))
    delay_seconds = models.PositiveIntegerField(
        default=8, verbose_name=_("Delay before showing (seconds)"),
        help_text=_("Also opens earlier if the visitor moves to leave the page (desktop)."),
    )
    reshow_after_days = models.PositiveIntegerField(
        default=7, verbose_name=_("Show again after (days)"),
        help_text=_("After a visitor closes the popup. Visitors who submit never see it again."),
    )
    excluded_paths = models.TextField(
        default=DEFAULT_EXCLUDED_PATHS, blank=True, verbose_name=_("Hide on these paths"),
        help_text=_("One path prefix per line, e.g. /blog/ hides it on every blog page."),
    )

    eyebrow = models.CharField(max_length=80, default="Exclusive for healthcare providers", blank=True)
    step1_question = models.CharField(max_length=200, default="Which best describes your organisation?")
    step1_subtitle = models.CharField(max_length=250, blank=True,
                                      default="Tell us a little about you and we'll tailor the best offer.")
    step2_question = models.CharField(max_length=200, default="How many locations do you operate?")
    step2_subtitle = models.CharField(max_length=250, blank=True,
                                      default="This helps us recommend the right plan.")
    privacy_note = models.CharField(
        max_length=250, blank=True,
        default="We respect your privacy. No spam — just your offer and a quick call if you want one.",
    )
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        db_table = "lead_popup"
        verbose_name = _("Lead popup")

    def __str__(self):
        return "Lead popup settings"

    @classmethod
    def load(cls):
        obj, _ = cls.objects.get_or_create(pk=1)
        return obj

    def save(self, *args, **kwargs):
        self.pk = 1
        super().save(*args, **kwargs)

    @property
    def excluded_path_list(self) -> list[str]:
        return [p.strip() for p in self.excluded_paths.splitlines() if p.strip()]


class PopupChoice(UUIDModel):
    """An answer option for question 1 (organisation type) or question 2 (locations)."""

    class Step(models.TextChoices):
        ORGANISATION = "organisation", _("Q1 · Organisation type")
        LOCATIONS = "locations", _("Q2 · Number of locations")

    class OfferType(models.TextChoices):
        OFFER = "offer", _("Exclusive offer")
        GUIDE = "guide", _("Guide / resource")

    step = models.CharField(max_length=20, choices=Step.choices, db_index=True)
    label = models.CharField(max_length=80, verbose_name=_("Label"))
    description = models.CharField(max_length=160, blank=True, verbose_name=_("Short description"))
    icon = models.CharField(max_length=40, blank=True, default="building",
                            help_text=_("Icon name, e.g. building, stethoscope, flask, map-pin, layers."))
    is_active = models.BooleanField(default=True, db_index=True)
    sort_order = models.PositiveIntegerField(default=0, db_index=True)

    # ── Step 3 content, used by organisation (Q1) choices only ──────────────
    offer_type = models.CharField(max_length=10, choices=OfferType.choices, default=OfferType.OFFER, blank=True)
    offer_title = models.CharField(max_length=150, blank=True, verbose_name=_("Offer heading"))
    offer_description = models.TextField(blank=True, verbose_name=_("Offer description"))
    cta_label = models.CharField(max_length=60, blank=True, default="Get my offer", verbose_name=_("Button text"))
    success_message = models.TextField(blank=True, verbose_name=_("Thank-you message"))
    resource_url = models.CharField(
        max_length=300, blank=True, verbose_name=_("Guide / resource link"),
        help_text=_("Shown as a download button after submitting (e.g. a PDF from the Media library)."),
    )
    lead_business_type = models.CharField(max_length=20, blank=True, verbose_name=_("CRM business type"))
    product_interest = models.CharField(max_length=50, blank=True, verbose_name=_("CRM product interest"))

    class Meta:
        db_table = "lead_popup_choices"
        ordering = ["step", "sort_order", "label"]
        verbose_name = _("Popup choice")
        verbose_name_plural = _("Popup choices")

    def __str__(self):
        return f"{self.get_step_display()} — {self.label}"


class PopupSubmission(TimeStampedModel):
    """One completed popup, with the answers as they read at submit time."""

    lead = models.ForeignKey("crm.Lead", null=True, blank=True, on_delete=models.SET_NULL,
                             related_name="popup_submissions")
    organisation = models.ForeignKey(PopupChoice, null=True, on_delete=models.SET_NULL, related_name="+")
    locations = models.ForeignKey(PopupChoice, null=True, on_delete=models.SET_NULL, related_name="+")
    organisation_label = models.CharField(max_length=80)
    locations_label = models.CharField(max_length=80)
    offer_title = models.CharField(max_length=150, blank=True)
    full_name = models.CharField(max_length=200)
    email = models.EmailField()
    phone = models.CharField(max_length=20)
    page_url = models.CharField(max_length=500, blank=True)

    class Meta:
        db_table = "lead_popup_submissions"
        ordering = ["-created_at"]
        verbose_name = _("Popup submission")
        verbose_name_plural = _("Popup submissions")

    def __str__(self):
        return f"{self.full_name} — {self.organisation_label} / {self.locations_label}"
