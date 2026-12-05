"""CuraSuite — Pages Views"""
from django.http import Http404
from django.shortcuts import render

from apps.seo.selectors import get_seo_for_object

from . import content
from .selectors import get_home_page, get_page_by_slug

# The two flagship products, in display order, shown across home/about/pricing.
FLAGSHIP = ["curaos", "curalabs"]


def _flagship_products() -> list:
    """CuraOS + CuraLabs with pricing, each with its screen tour attached."""
    from apps.products.content import PRODUCT_FLOWS
    from apps.products.selectors import get_products_with_pricing

    products = get_products_with_pricing(FLAGSHIP)
    ordered = [products[s] for s in FLAGSHIP if s in products]
    for p in ordered:
        p.flow = PRODUCT_FLOWS.get(p.slug, [])
    return ordered


def home(request):
    from apps.blogs.selectors import get_published_blogs
    from apps.products.content import JOURNEYS
    from apps.settings_app.selectors import get_testimonials

    context = {
        "page": get_home_page(),
        "hero": content.HOME_HERO,
        "why": content.WHY,
        "demo_steps": content.DEMO_STEPS,
        "journeys": [JOURNEYS["curaos"], JOURNEYS["curalabs"]],
        "stats": content.STATS,
        "platforms": content.PLATFORMS,
        "showcase_products": [],
        "testimonials": [],
        "recent_blogs": [],
    }
    try:
        context["showcase_products"] = _flagship_products()
        context["testimonials"] = get_testimonials(limit=8)
        context["recent_blogs"] = get_published_blogs(limit=3)
    except Exception:
        pass
    return render(request, "pages/home.html", context)


def page_detail(request, slug: str):
    page = get_page_by_slug(slug)
    if not page or not page.is_published:
        raise Http404(f"Page '{slug}' not found.")
    seo = get_seo_for_object(page)

    context = {
        "page":        page,
        "breadcrumbs": page.breadcrumbs,
        "seo":         seo,
        "stats":       content.STATS,
    }

    # Solutions pages are sales pages per audience: doctors/clinics/hospitals
    # (CuraOS + CuraCMS) or pathology labs (CuraLabs).
    if page.template == "solutions" or slug.startswith("solutions/"):
        audience = "labs" if "labs" in slug else "doctors"
        solution = content.SOLUTIONS[audience]
        context.update({"audience": audience, "solution": solution, "hero": solution["hero"]})
        try:
            from apps.products.content import PRODUCT_FLOWS
            from apps.products.selectors import get_faqs_for_products, get_products_with_pricing
            from apps.settings_app.selectors import get_global_faqs, get_testimonials

            products = get_products_with_pricing(solution["products"])
            ordered = [products[s] for s in solution["products"] if s in products]
            for p in ordered:
                p.flow = PRODUCT_FLOWS.get(p.slug, [])
            context["solution_products"] = ordered
            context["testimonials"] = get_testimonials([p.name for p in ordered], limit=6)
            context["faqs"] = get_faqs_for_products(solution["products"], limit=6) + list(
                get_global_faqs(["general"], limit=3)
            )
        except Exception:
            pass
        return render(request, "pages/solutions.html", context)

    if page.template == "about" or slug == "about":
        context.update({
            "hero": content.ABOUT_HERO,
            "story": content.ABOUT_STORY,
            "values": content.VALUES,
        })
        try:
            from apps.settings_app.selectors import get_testimonials

            context["showcase_products"] = _flagship_products()
            context["testimonials"] = get_testimonials(limit=8)
        except Exception:
            pass

    if page.page_type == "pricing" or slug == "pricing":
        context.update({"hero": content.PRICING_HERO, "included_items": content.INCLUDED_ITEMS})
        try:
            from apps.products.selectors import get_products_with_pricing
            from apps.settings_app.selectors import get_global_faqs

            context["pricing_products"] = _flagship_products()
            context["website_addon"] = get_products_with_pricing(["curacms"]).get("curacms")
            context["pricing_faqs"] = get_global_faqs(["pricing", "general"])
        except Exception:
            pass

    return render(request, f"pages/{page.template}.html", context)
