"""CuraSuite — Menus Context Processor."""


def navigation(request):
    try:
        from apps.settings_app.models import SocialLinks
        social_links = SocialLinks.load()
    except Exception:
        social_links = None

    try:
        from apps.products.models import Product
        all_products = list(Product.objects.order_by("sort_order"))
    except Exception:
        all_products = []

    return {
        "SOCIAL_LINKS": social_links,
        "ALL_PRODUCTS": all_products,
        "PRIMARY_NAV": [
            {"label": "Home", "url": "/", "has_dropdown": False, "children": []},
            {"label": "About Us", "url": "/about/", "has_dropdown": False, "children": []},
            {
                "label": "Products",
                "url": "/products/",
                "has_dropdown": True,
                "children": [
                    {"label": "CuraOS",   "url": "/products/curaos/",   "icon": "stethoscope",
                     "description": "AI-based clinic & hospital management · ABDM integrated"},
                    {"label": "CuraLabs", "url": "/products/curalabs/", "icon": "test-tube",
                     "description": "Digital experience platform for labs of every scale"},
                ],
            },
            {
                "label": "Solutions",
                "url": "/solutions/doctors/",
                "has_dropdown": True,
                "children": [
                    {"label": "For Doctors, Clinics & Hospitals", "url": "/solutions/doctors/", "icon": "building",
                     "description": "Run your practice by the book and bring in new patients"},
                    {"label": "For Pathology Labs", "url": "/solutions/pathology-labs/", "icon": "flask",
                     "description": "Online booking, home collection & instant reports"},
                ],
            },
            {"label": "Pricing", "url": "/pricing/", "has_dropdown": False, "children": []},
            {"label": "Blogs",   "url": "/blog/",    "has_dropdown": False, "children": []},
            {"label": "Contact", "url": "/contact/", "has_dropdown": False, "children": []},
        ],
    }
