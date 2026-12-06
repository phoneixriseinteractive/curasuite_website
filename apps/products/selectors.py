"""
CuraSuite — Products Selectors
All read/query logic for products. Views and services call these — never raw ORM.
"""

from django.db.models import Prefetch, QuerySet

from .models import Product, ProductFAQ, ProductFeature, ProductPricing, ProductScreenshot


def get_all_products() -> QuerySet:
    """Return all published products ordered by sort_order."""
    return Product.objects.order_by("sort_order", "name")


def get_product_by_slug(slug: str) -> Product | None:
    """Return a single published product by slug, or None."""
    return Product.objects.filter(slug=slug).first()


def get_product_by_name(name: str) -> Product | None:
    """Published product by display name ("CuraOS"), as forms store product_interest."""
    return Product.objects.filter(name__iexact=name).first() if name else None


def get_product_by_key(key: str) -> Product | None:
    """Return a single published product by its key (curacms, curalabs, curasuite)."""
    return Product.objects.filter(key=key).first()


def get_product_with_full_detail(slug: str) -> Product | None:
    """
    Return a product with all related data prefetched.
    Use this for the product landing page to avoid N+1 queries.
    """
    return (
        Product.objects.filter(slug=slug)
        .prefetch_related(
            Prefetch("features", queryset=ProductFeature.objects.order_by("sort_order")),
            Prefetch("pricing_tiers", queryset=ProductPricing.objects.order_by("sort_order")),
            Prefetch("faqs", queryset=ProductFAQ.objects.order_by("sort_order")),
            Prefetch("screenshots", queryset=ProductScreenshot.objects.order_by("sort_order")),
            "integrations",
        )
        .first()
    )


def get_products_for_homepage() -> QuerySet:
    """
    Return published products with only the fields needed for the homepage cards.
    Avoids fetching heavy fields like long_description.
    """
    return Product.objects.only(
        "id", "key", "name", "slug", "tagline", "short_description", "icon", "color", "sort_order"
    ).order_by("sort_order")


def get_featured_pricing_tier(product: Product) -> ProductPricing | None:
    """Return the featured pricing tier for a product (for homepage pricing preview)."""
    return product.pricing_tiers.filter(is_featured=True).first()


def get_products_with_pricing(slugs: list[str]) -> dict[str, Product]:
    """
    Return published products for the given slugs, keyed by slug, with pricing
    tiers and features prefetched in display order (home, about, pricing and
    solutions pages).
    """
    products = Product.objects.filter(slug__in=slugs).prefetch_related(
        Prefetch("pricing_tiers", queryset=ProductPricing.objects.order_by("sort_order")),
        Prefetch("features", queryset=ProductFeature.objects.order_by("sort_order")),
    )
    return {p.slug: p for p in products}


def get_faqs_for_products(slugs: list[str], limit: int = 8) -> list[ProductFAQ]:
    """FAQs of the given products (in the order of ``slugs``), for solutions pages."""
    published = Product.objects.filter(slug__in=slugs)  # manager = published + active only
    faqs = ProductFAQ.objects.filter(product__in=published).select_related("product")
    ordered = sorted(faqs, key=lambda f: (slugs.index(f.product.slug), f.sort_order))
    return ordered[:limit]
