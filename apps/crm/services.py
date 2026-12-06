"""CuraSuite — CRM Services"""
import logging
from django.db import transaction
from django.utils import timezone
from .models import DemoRequest, Lead, LeadActivity
from .selectors import get_lead_by_email

logger = logging.getLogger(__name__)


def _log_activity(lead: Lead, activity_type: str, description: str = "", performed_by=None):
    LeadActivity.objects.create(
        lead=lead, activity_type=activity_type,
        description=description, performed_by=performed_by,
    )


@transaction.atomic
def capture_lead(
    *,
    full_name: str,
    email: str = "",
    phone: str = "",
    organization: str = "",
    city: str = "",
    message: str = "",
    business_type: str = "",
    specialty: str = "",
    product_interest: str = "",
    source: str = Lead.Source.OTHER,
    utm_source: str = "",
    utm_medium: str = "",
    utm_campaign: str = "",
    utm_content: str = "",
    referrer_url: str = "",
) -> tuple[Lead, bool]:
    """
    Create or update a lead from a form submission.
    Returns (lead, created) tuple.

    Deduplication: matches on email first (if provided), then falls back to
    phone number. This supports appointment forms where email is optional.
    """
    existing = None
    if email:
        existing = get_lead_by_email(email)
    if not existing and phone:
        existing = Lead.objects.filter(phone=phone).first()

    if existing:
        # Update fields that may have changed
        existing.email        = email or existing.email
        existing.phone        = phone or existing.phone
        existing.organization = organization or existing.organization
        existing.city         = city or existing.city
        existing.specialty    = specialty or existing.specialty
        if message:
            existing.message  = message
        existing.save(update_fields=["email", "phone", "organization", "city", "specialty", "message", "updated_at"])
        _log_activity(existing, LeadActivity.ActivityType.NOTE_ADDED,
                      f"Re-submitted form from source: {source}")
        logger.info("Lead updated: %s", email or phone)
        return existing, False

    lead = Lead.objects.create(
        full_name=full_name, email=email, phone=phone,
        organization=organization, city=city, message=message,
        business_type=business_type, specialty=specialty,
        product_interest=product_interest,
        source=source, utm_source=utm_source, utm_medium=utm_medium,
        utm_campaign=utm_campaign, utm_content=utm_content,
        referrer_url=referrer_url,
    )
    _log_activity(lead, LeadActivity.ActivityType.CREATED, f"Lead captured via {source}")
    logger.info("Lead created: %s", email or phone)
    return lead, True


@transaction.atomic
def create_demo_request(
    *,
    lead: Lead,
    product_interest: str = "",
    preferred_date=None,
    preferred_time: str = "",
) -> DemoRequest:
    """Create a demo request linked to an existing lead."""
    demo = DemoRequest.objects.create(
        lead=lead,
        product_interest=product_interest,
        preferred_date=preferred_date,
        preferred_time=preferred_time,
    )
    _log_activity(lead, LeadActivity.ActivityType.DEMO_BOOKED,
                  f"Demo requested for: {product_interest}")
    lead.status = Lead.Status.DEMO_SCHEDULED
    lead.save(update_fields=["status", "updated_at"])
    return demo


def send_appointment_confirmation(*, email: str, full_name: str, product: str, phone: str = "",
                                  organization: str = "", city: str = "", specialty: str = "") -> None:
    """Email the visitor that their demo request (Book Demo widget / landing-page form) was
    received. Skipped when they left the optional email blank."""
    from apps.core.services import send_branded_email
    from apps.products.selectors import get_product_by_name
    from apps.seo.schema import get_site_url

    product_obj = get_product_by_name(product)
    send_branded_email(
        to=email,
        subject=f"Your {product or 'CuraSuite'} demo request is confirmed",
        template="appointment_confirmation",
        context={
            "name": full_name, "product": product or "CuraSuite", "phone": phone,
            "organization": organization, "city": city,
            # CuraLabs visitors never pick a specialty (always Pathology Lab) — don't echo it.
            "specialty": "" if product == "CuraLabs" else dict(Lead.Specialty.choices).get(specialty, ""),
            "product_url": f"{get_site_url()}{product_obj.get_absolute_url()}" if product_obj else "",
        },
    )


@transaction.atomic
def update_lead_status(lead: Lead, new_status: str, performed_by=None) -> Lead:
    """Update a lead's pipeline status and log the change."""
    old_status = lead.status
    lead.status = new_status
    lead.save(update_fields=["status", "updated_at"])
    _log_activity(
        lead, LeadActivity.ActivityType.STATUS_CHANGED,
        f"Status: {old_status} → {new_status}",
        performed_by=performed_by,
    )
    return lead
