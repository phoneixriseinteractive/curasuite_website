"""CuraSuite — Lead popup services."""
import logging

from django.db import transaction

from apps.crm.models import Lead, LeadNote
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
    # A returning visitor is merged into their existing lead (which keeps its original
    # source), so record the popup on the lead itself where sales will see it.
    LeadNote.objects.create(lead=lead, content=_popup_note(submission))
    send_popup_offer_email(submission, organisation)
    logger.info("Popup submission from %s (%s / %s)", email, organisation.label, locations.label)
    return submission


def _popup_note(submission: PopupSubmission) -> str:
    lines = [
        "Website popup submission",
        f"Organisation: {submission.organisation_label}",
        f"Locations: {submission.locations_label}",
        f"Offer shown: {submission.offer_title or '—'}",
    ]
    if submission.page_url:
        lines.append(f"Page: {submission.page_url}")
    return "\n".join(lines)


def send_popup_offer_email(submission: PopupSubmission, organisation: PopupChoice) -> None:
    """Email the visitor the offer (or guide link) they just unlocked in the popup."""
    from apps.core.services import send_branded_email
    from apps.seo.schema import get_site_url

    site = get_site_url()
    resource_url = organisation.resource_url
    if resource_url.startswith("/"):
        resource_url = site + resource_url
    is_guide = organisation.offer_type == PopupChoice.OfferType.GUIDE
    title = organisation.offer_title
    send_branded_email(
        to=submission.email,
        subject=(title if title else "Thank you for your interest in CuraSuite")[:150],
        template="popup_offer",
        context={
            "name": submission.full_name, "is_guide": is_guide,
            "offer_title": title, "offer_description": organisation.offer_description,
            "resource_url": resource_url,
            "demo_url": f"{site}/contact/",
            "organisation_label": submission.organisation_label,
            "locations_label": submission.locations_label,
        },
    )


def _int(value, default: int) -> int:
    try:
        return max(0, int(value))
    except (TypeError, ValueError):
        return default
