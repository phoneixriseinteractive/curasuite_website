"""CuraSuite — Core services: branded transactional email."""
import logging

from django.conf import settings
from django.core.mail import EmailMultiAlternatives
from django.db import transaction
from django.template.loader import render_to_string

logger = logging.getLogger(__name__)


def email_context() -> dict:
    """Values every email template can use (templates/emails/base.html)."""
    from apps.integrations.models import SiteSettings
    from apps.seo.schema import get_site_url

    site_settings = SiteSettings.load()
    return {
        "site_url": get_site_url(),
        "whatsapp_phone": site_settings.whatsapp_phone,
        "contact_email": "hello@curasuite.app",
    }


def send_branded_email(*, to: str, subject: str, template: str, context: dict) -> None:
    """Send templates/emails/<template>.html (+ .txt) to one visitor, once the current
    database transaction commits. Never raises: a mail failure is logged, so the form
    that triggered it still succeeds."""
    if not to:
        return
    ctx = {**email_context(), **context, "subject": subject}

    def _send():
        try:
            text = render_to_string(f"emails/{template}.txt", ctx)
            html = render_to_string(f"emails/{template}.html", ctx)
            message = EmailMultiAlternatives(
                subject=subject, body=text, from_email=settings.DEFAULT_FROM_EMAIL,
                to=[to], reply_to=[ctx["contact_email"]],
            )
            message.attach_alternative(html, "text/html")
            message.send()
            logger.info("Sent '%s' email to %s", template, to)
        except Exception:  # noqa: BLE001 — never let email break the visitor's form
            logger.exception("Failed to send '%s' email to %s", template, to)

    transaction.on_commit(_send)
