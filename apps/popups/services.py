"""CuraSuite — Lead popup services."""
import logging

from django.db import transaction

from apps.crm.models import Lead
from apps.crm.services import capture_lead

from .models import LeadPopup, PopupChoice, PopupSubmission

logger = logging.getLogger(__name__)

# Fields editable from /manage/ → Lead Popup → settings form.
SETTINGS_TEXT_FIELDS = [
    "eyebrow", "step1_question", "step1_subtitle", "step2_question", "step2_subtitle",
    "privacy_note", "excluded_paths",
]
CHOICE_TEXT_FIELDS = [
    "label", "description", "icon", "offer_type", "offer_title", "offer_description",
    "cta_label", "success_message", "resource_url", "lead_business_type", "product_interest",
]


def update_popup_settings(data) -> LeadPopup:
    popup = LeadPopup.load()
    popup.is_enabled = "is_enabled" in data
    popup.delay_seconds = _int(data.get("delay_seconds"), popup.delay_seconds)
    popup.reshow_after_days = _int(data.get("reshow_after_days"), popup.reshow_after_days)
    for field in SETTINGS_TEXT_FIELDS:
        if field in data:
            setattr(popup, field, data.get(field, "").strip())
    popup.save()
    return popup


def save_choice(data, choice: PopupChoice | None = None) -> PopupChoice:
    choice = choice or PopupChoice()
    if data.get("step") in PopupChoice.Step.values:
        choice.step = data["step"]
    for field in CHOICE_TEXT_FIELDS:
        if field in data:
            setattr(choice, field, data.get(field, "").strip())
    choice.is_active = "is_active" in data
    choice.sort_order = _int(data.get("sort_order"), choice.sort_order or 0)
    choice.save()
    return choice


@transaction.atomic
def submit_popup(*, organisation: PopupChoice, locations: PopupChoice, full_name: str,
                 email: str, phone: str, page_url: str = "") -> PopupSubmission:
    """Store the popup answers and capture (or update) the CRM lead."""
    business_type = organisation.lead_business_type
    if business_type not in Lead.BusinessType.values:
        business_type = ""
    lead, _ = capture_lead(
        full_name=full_name,
        email=email,
        phone=phone,
        business_type=business_type,
        product_interest=organisation.product_interest,
        message=f"Website popup: {organisation.label} · {locations.label} → {organisation.offer_title or 'offer'}",
        source=Lead.Source.POPUP,
        referrer_url=page_url,
    )
    submission = PopupSubmission.objects.create(
        lead=lead,
        organisation=organisation,
        locations=locations,
        organisation_label=organisation.label,
        locations_label=locations.label,
        offer_title=organisation.offer_title,
        full_name=full_name,
        email=email,
        phone=phone,
        page_url=page_url[:500],
    )
    logger.info("Popup submission from %s (%s / %s)", email, organisation.label, locations.label)
    return submission


def _int(value, default: int) -> int:
    try:
        return max(0, int(value))
    except (TypeError, ValueError):
        return default
