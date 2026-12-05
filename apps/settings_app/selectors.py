"""CuraSuite — Settings App Selectors"""
from django.db.models import Q, QuerySet
from django.utils import timezone

from .models import AnnouncementBar, GlobalFAQ, Testimonial


def get_product_testimonials(product_name: str, limit: int = 3) -> QuerySet:
    """Approved testimonials tagged with this product (Testimonial.product holds the product name)."""
    return Testimonial.objects.filter(
        status=Testimonial.Status.APPROVED, product__iexact=product_name
    ).order_by("-is_featured", "sort_order")[:limit]


def get_testimonials(products: list[str] | None = None, limit: int = 8) -> QuerySet:
    """
    Approved testimonials for the public site, featured first. ``products``
    limits them to those product names (plus untagged, general ones).
    """
    qs = Testimonial.objects.filter(status=Testimonial.Status.APPROVED)
    if products:
        qs = qs.filter(product__in=list(products) + [""])
    return qs.order_by("-is_featured", "sort_order")[:limit]


def get_global_faqs(categories: list[str], limit: int | None = None) -> QuerySet:
    """Active site-wide FAQs in the given categories, in display order."""
    qs = GlobalFAQ.objects.filter(category__in=categories, is_active=True).order_by("sort_order")
    return qs[:limit] if limit else qs


def get_active_announcement() -> AnnouncementBar | None:
    """The newest active announcement bar inside its (optional) show window."""
    now = timezone.now()
    return (
        AnnouncementBar.objects.filter(is_active=True)
        .filter(Q(starts_at__isnull=True) | Q(starts_at__lte=now))
        .filter(Q(ends_at__isnull=True) | Q(ends_at__gt=now))
        .order_by("-created_at")
        .first()
    )
