"""CuraSuite — {% lead_popup %} renders the qualification popup where it's enabled."""
from django import template

from ..selectors import get_popup_for_path

register = template.Library()


@register.inclusion_tag("popups/lead_popup.html", takes_context=True)
def lead_popup(context):
    request = context.get("request")
    data = None
    if request is not None:
        try:
            data = get_popup_for_path(request.path)
        except Exception:  # never let the popup break a page (e.g. table missing pre-migrate)
            data = None
    return {"data": data, "request": request, "csrf_token": context.get("csrf_token"),
            "SITE_SETTINGS": context.get("SITE_SETTINGS")}
