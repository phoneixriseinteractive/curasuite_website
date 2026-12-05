"""
CuraSuite — Static marketing copy for the public pages.

Section copy that isn't (yet) editable in /manage/ lives here so the templates
stay markup-only (same pattern as ``apps/products/content.py``). Views pass
these structures to the templates; database content (products, pricing tiers,
testimonials, FAQs, blogs) is always fetched through selectors.
"""

# ── Shared across pages ──────────────────────────────────────────────────────

# Counter strip. ``value`` is animated from 0; ``decimals`` for values like 4.9.
STATS = [
    {"value": 500, "suffix": "+", "label": "Clinics, hospitals & labs"},
    {"value": 15, "suffix": "+", "label": "Cities across India"},
    {"value": 10, "suffix": "L+", "label": "Patients served"},
    {"value": 4.9, "decimals": 1, "suffix": "★", "label": "Average customer rating"},
]

DEMO_STEPS = [
    {"icon": "calendar", "title": "Book a demo",
     "description": "A 30-minute walkthrough of CuraOS or CuraLabs, tailored to your practice or lab."},
    {"icon": "layers", "title": "We configure it",
     "description": "Your doctors, tests, prices, branches and staff roles set up by our team — not yours."},
    {"icon": "graduation-cap", "title": "Train your team",
     "description": "Live training for every role, from the front desk to the pharmacy counter."},
    {"icon": "rocket", "title": "Go live",
     "description": "Most clinics and labs are fully live in 7–14 days, with ongoing support after."},
]

PLATFORMS = [
    {"icon": "globe", "title": "Web", "description": "Works in any modern browser — nothing to install, log in from anywhere."},
    {"icon": "smartphone", "title": "Mobile", "description": "Check the queue, approve reports or see today's revenue on your phone."},
    {"icon": "monitor", "title": "Desktop", "description": "A focused workspace for the reception, billing and pharmacy counters."},
]

WHY = [
    {"icon": "sparkles", "title": "AI built in, not bolted on",
     "description": "Report summaries in voice and text, smart inventory lists and a 24/7 assistant — included."},
    {"icon": "link", "title": "ABDM integrated",
     "description": "Create and link ABHA IDs and share health records the way India's digital health mission expects."},
    {"icon": "shield-check", "title": "Standardised & secure",
     "description": "Consistent workflows, role-based access, daily backups and data hosted in India."},
    {"icon": "infinity", "title": "Unlimited staff access",
     "description": "From receptionist to pharmacist — every team member gets a login. No per-user fees."},
    {"icon": "layers", "title": "Every scale",
     "description": "A single-doctor clinic, a multi-specialty hospital, one lab or fifty branches."},
    {"icon": "headphones", "title": "Real humans, on call",
     "description": "Setup, migration and training by our team, then responsive support in your language."},
]


# ── Home ─────────────────────────────────────────────────────────────────────

HOME_HERO = {
    "eyebrow": "AI-based healthcare platform · ABDM integrated",
    "title": "Make your <span class=\"cs-rotator\" data-words=\"clinic|hospital|lab\">clinic</span> digital.",
    "lead": "CuraSuite brings AI-powered management to clinics and hospitals with <strong>CuraOS</strong>, and a complete digital experience to labs of every size with <strong>CuraLabs</strong> — organised, standardised and live in days.",
    "badges": ["ABDM integrated", "Setup & training included", "Live in 7–14 days"],
}


# ── About ────────────────────────────────────────────────────────────────────

ABOUT_HERO = {
    "eyebrow": "About CuraSuite",
    "title": "Technology that lets healthcare teams <span class=\"cs-grad-text\">focus on care</span>.",
    "lead": "We're PhoenixRise Interactive — the team behind CuraSuite. We build software that makes clinics, hospitals and labs across India organised, standardised and digital.",
    "badges": ["Built in India", "Healthcare-only focus", "500+ providers"],
}

ABOUT_STORY = {
    "title": "Why we built CuraSuite",
    "paragraphs": [
        "We kept meeting the same people: a doctor whose reception desk was buried under paper registers, a lab owner losing patients to a big franchise with a slick app, a pharmacist discovering expired stock at the back of a shelf.",
        "They didn't need more software. They needed <strong>one</strong> system designed around how Indian clinics and labs actually work — affordable, fast to set up, and simple enough for every member of staff.",
        "So we built CuraSuite: <strong>CuraOS</strong> to run clinics and hospitals by the book, and <strong>CuraLabs</strong> to give every lab the digital experience of a large chain. With AI doing the paperwork and ABDM integration built in, small teams can deliver big-hospital standards.",
    ],
    "milestones": [
        {"year": "Idea", "text": "Months spent at clinic front desks and lab counters, mapping real workflows."},
        {"year": "Launch", "text": "First clinics go digital; doctor websites with online booking go live."},
        {"year": "CuraLabs", "text": "Labs get online booking, home collection and instant reports."},
        {"year": "CuraOS", "text": "Full clinic & hospital management with AI and ABDM integration."},
    ],
}

VALUES = [
    {"icon": "heart", "title": "Patients first",
     "description": "Every feature is judged by one question: does it make care faster, safer or kinder?"},
    {"icon": "shield-check", "title": "Trust by default",
     "description": "Health data is sacred. Security, privacy and reliability are never optional extras."},
    {"icon": "zap", "title": "Simple beats clever",
     "description": "If a receptionist can't learn it in an afternoon, we haven't finished designing it."},
    {"icon": "award", "title": "Standards for everyone",
     "description": "A single-doctor clinic deserves the same quality of systems as a corporate hospital."},
    {"icon": "users", "title": "Partners, not vendors",
     "description": "We set you up, train your team and stay on call. Your growth is our success metric."},
    {"icon": "map-pin", "title": "Made for India",
     "description": "GST billing, ABDM, WhatsApp, regional workflows — designed here, for here."},
]


# ── Solutions ────────────────────────────────────────────────────────────────

SOLUTIONS = {
    "doctors": {
        "hero": {
            "eyebrow": "For Doctors, Clinics & Hospitals",
            "title": "More patients. Less paperwork. <span class=\"cs-grad-text\">One platform.</span>",
            "lead": "AI-based healthcare solutions for clinics and hospitals. <strong>CuraOS</strong> runs every desk inside your practice, and <strong>CuraCMS</strong> brings new patients to your door with a professional website and online booking.",
            "badges": ["ABDM integrated", "GST-ready billing", "Unlimited staff logins"],
        },
        "pains": [
            {"icon": "phone", "title": "The phone never stops",
             "description": "Reception spends the day answering timing and appointment calls instead of looking after patients."},
            {"icon": "file-text", "title": "Paper registers & manual bills",
             "description": "Handwritten records, lost prescriptions and end-of-day billing that never quite adds up."},
            {"icon": "clock", "title": "Chaotic waiting rooms",
             "description": "No view of who's next, walk-ins clash with appointments and patients leave frustrated."},
            {"icon": "package", "title": "Pharmacy surprises",
             "description": "Medicines run out without warning while expired batches sit unnoticed on the shelf."},
            {"icon": "search", "title": "New patients can't find you",
             "description": "When someone searches for a doctor nearby, they find your competitors — not you."},
            {"icon": "alert-circle", "title": "Every doctor does it differently",
             "description": "No standard process, so quality depends on who is on duty that day."},
        ],
        "products": ["curaos", "curacms"],
        "product_interest": [("CuraOS", "CuraOS — Clinic & hospital management"),
                             ("CuraCMS", "CuraCMS — Website for doctors"),
                             ("Not sure", "Not sure yet")],
        "org_placeholder": "Clinic / hospital name",
        "demo_title": "See CuraOS &amp; CuraCMS in action",
    },
    "labs": {
        "hero": {
            "eyebrow": "For Pathology Labs",
            "title": "Make your lab digital. <span class=\"cs-grad-text\">Compete with the chains.</span>",
            "lead": "<strong>CuraLabs</strong> is an AI-based digital experience platform for every scale of lab — from a single collection centre to a multi-branch network. Standardise your lab with the large franchises.",
            "badges": ["Single to multi-branch", "Home collection built in", "Reports on WhatsApp"],
        },
        "pains": [
            {"icon": "search", "title": "Invisible online",
             "description": "Patients search a test on Google and book with a franchise app because your lab isn't there."},
            {"icon": "phone", "title": "Booking by phone only",
             "description": "Every booking and home-collection request needs a call — and missed calls are missed revenue."},
            {"icon": "file-text", "title": "Reports chased all day",
             "description": "Your counter spends hours handing out printouts and answering \"is my report ready?\""},
            {"icon": "layers", "title": "Branches that don't match",
             "description": "Different prices, processes and report formats at every centre erode patient trust."},
            {"icon": "package", "title": "Kits expire unnoticed",
             "description": "Reagents run short in one branch and expire in another — and nobody knows until it's too late."},
            {"icon": "users", "title": "Patients don't come back",
             "description": "No reminders, no packages, no follow-up — so one-time tests stay one-time."},
        ],
        "products": ["curalabs"],
        "product_interest": [("CuraLabs", "CuraLabs — Digital platform for labs"),
                             ("Not sure", "Not sure yet")],
        "org_placeholder": "Lab name",
        "demo_title": "See CuraLabs in action",
    },
}


# ── Pricing ──────────────────────────────────────────────────────────────────

PRICING_HERO = {
    "eyebrow": "Pricing",
    "title": "Simple, honest pricing. <span class=\"cs-grad-text\">Unlimited staff.</span>",
    "lead": "No per-user fees and no surprises. Every plan includes setup, training and support — pick the product built for you.",
    "badges": ["Free setup & training", "No per-user fees", "Cancel anytime"],
}

INCLUDED_ITEMS = [
    {"icon": "rocket", "title": "Free setup", "description": "Our team configures everything for you within days of signup."},
    {"icon": "graduation-cap", "title": "Staff training", "description": "Live training for every role in your clinic or lab."},
    {"icon": "infinity", "title": "Unlimited users", "description": "Every staff member gets a login — no per-seat pricing."},
    {"icon": "link", "title": "ABDM ready", "description": "ABHA creation, linking and health-record sharing."},
    {"icon": "lock", "title": "SSL & security", "description": "HTTPS, role-based access and encrypted data on every plan."},
    {"icon": "database", "title": "Daily backups", "description": "Your data is automatically backed up every day, in India."},
    {"icon": "refresh-cw", "title": "Free updates", "description": "New features and improvements at no extra charge."},
    {"icon": "headphones", "title": "Human support", "description": "Phone, WhatsApp and email support during business hours."},
]
