"""CuraSuite — Lead popup selectors."""
from django.db.models import QuerySet

from .models import LeadPopup, PopupChoice, PopupSubmission


def get_popup_settings() -> LeadPopup:
    return LeadPopup.load()


def get_choices(step: str, active_only: bool = True) -> QuerySet:
    qs = PopupChoice.objects.filter(step=step)
    if active_only:
        qs = qs.filter(is_active=True)
    return qs.order_by("sort_order", "label")


def get_active_choice(pk, step: str) -> PopupChoice | None:
    return PopupChoice.objects.filter(pk=pk, step=step, is_active=True).first()


def is_path_excluded(popup: LeadPopup, path: str) -> bool:
    return any(path.startswith(prefix) for prefix in popup.excluded_path_list)


def get_popup_for_path(path: str) -> dict | None:
    """
    Everything the public popup needs for this request path, or None when it
    shouldn't render (disabled, excluded path, or no active choices).
    """
    popup = get_popup_settings()
    if not popup.is_enabled or is_path_excluded(popup, path):
        return None
    organisations = list(get_choices(PopupChoice.Step.ORGANISATION))
    locations = list(get_choices(PopupChoice.Step.LOCATIONS))
    if not organisations or not locations:
        return None
    return {"popup": popup, "organisations": organisations, "locations": locations}


def get_recent_submissions(limit: int = 50) -> QuerySet:
    return PopupSubmission.objects.select_related("lead").order_by("-created_at")[:limit]
