"""Seed the lead popup with its default questions and offers (all editable in /manage/)."""
from django.db import migrations

OFFER_HOSPITAL = {
    "label": "Hospital", "description": "Multi-department, IPD & beds", "icon": "building",
    "offer_type": "offer", "offer_title": "Unlock your exclusive hospital offer",
    "offer_description": "Special pricing on CuraOS for hospitals, with free setup, data migration and staff training. Share your details and our team will send your personalised offer.",
    "cta_label": "Get my exclusive offer",
    "success_message": "Your exclusive offer is on its way! Our hospital solutions team will email it to you and call within one business day.",
    "lead_business_type": "hospital", "product_interest": "CuraOS",
}
OFFER_CLINIC = {
    "label": "Clinic", "description": "Single or multi-doctor practice", "icon": "stethoscope",
    "offer_type": "offer", "offer_title": "Unlock your exclusive clinic offer",
    "offer_description": "Special pricing on CuraOS for clinics, with free setup and staff training. Share your details and we'll send your personalised offer.",
    "cta_label": "Get my exclusive offer",
    "success_message": "Your exclusive offer is on its way! Our team will email it to you and call within one business day.",
    "lead_business_type": "clinic", "product_interest": "CuraOS",
}
GUIDE_PATHOLOGY = {
    "label": "Pathology", "description": "Diagnostic or collection lab", "icon": "flask",
    "offer_type": "guide", "offer_title": "Get the free Lab Growth Guide",
    "offer_description": "A practical guide to bringing your lab online — more bookings, home collections and repeat patients, with the playbook large franchises use.",
    "cta_label": "Send me the guide",
    "success_message": "Thank you! Your Lab Growth Guide is on its way to your inbox.",
    "lead_business_type": "pathology_lab", "product_interest": "CuraLabs",
}
LOCATIONS = [
    {"label": "Single location", "description": "One clinic, hospital or lab", "icon": "map-pin"},
    {"label": "Multiple locations", "description": "Two or more branches", "icon": "layers"},
]


def seed(apps, schema_editor):
    LeadPopup = apps.get_model("popups", "LeadPopup")
    PopupChoice = apps.get_model("popups", "PopupChoice")
    LeadPopup.objects.get_or_create(pk=1)
    if PopupChoice.objects.exists():
        return
    for i, data in enumerate([OFFER_HOSPITAL, OFFER_CLINIC, GUIDE_PATHOLOGY]):
        PopupChoice.objects.create(step="organisation", sort_order=i, **data)
    for i, data in enumerate(LOCATIONS):
        PopupChoice.objects.create(step="locations", sort_order=i, **data)


class Migration(migrations.Migration):
    dependencies = [("popups", "0001_initial")]
    operations = [migrations.RunPython(seed, migrations.RunPython.noop)]
