"""
CuraSuite — Static marketing copy for product detail pages.

Product-specific sections that aren't (yet) editable in /manage/ live here so
the template stays markup-only. ``get_page_content(slug)`` returns extra
template context for products/product_detail.html; products without an entry
get ``{}`` and render the generic layout.

``PRODUCT_FLOWS`` (auto-playing screen tours) and ``JOURNEYS`` (animated user
journeys) are shared with the home, about and solutions pages.
"""

CURACMS = {
    "cms_templates": [
        {"name": "General Physician", "icon": "stethoscope",
         "description": "Consultation hours, conditions treated, doctor credentials and one-tap booking."},
        {"name": "Dental Clinic", "icon": "sparkles",
         "description": "Treatment pages for implants, aligners and root canals, with before/after galleries."},
        {"name": "Physiotherapy & Rehab", "icon": "users",
         "description": "Condition-based service pages, home-visit enquiries and session packages."},
        {"name": "Skin & Hair Clinic", "icon": "eye",
         "description": "Procedure showcases, FAQs and consultation booking for dermatology practices."},
        {"name": "Ayurveda & Wellness", "icon": "lightbulb",
         "description": "Therapy listings, wellness programmes and patient education articles."},
        {"name": "Multi-Speciality Clinic", "icon": "layers",
         "description": "Department pages, multiple doctor profiles and per-doctor booking calendars."},
    ],
    "cms_appointment_steps": [
        {"title": "Patient books online",
         "description": "From any page of your website, 24/7 — choosing the doctor, date and preferred time."},
        {"title": "Request lands in your dashboard",
         "description": "Every booking appears instantly in the admin panel with the patient’s details and concern."},
        {"title": "Your team confirms",
         "description": "Call or WhatsApp the patient in one click and update the status as confirmed."},
        {"title": "Follow up and track",
         "description": "The patient CRM keeps the history, so follow-ups and repeat visits never slip."},
    ],
    "cms_integrations": [
        {"name": "WhatsApp", "icon": "message-circle",
         "description": "Floating WhatsApp button with a pre-filled message so patients reach you instantly."},
        {"name": "Gemini AI Chatbot", "icon": "sparkles",
         "description": "Answers common patient questions on your website around the clock."},
        {"name": "Google Analytics 4 & Tag Manager", "icon": "bar-chart",
         "description": "Track visitors, booking requests and campaign performance."},
        {"name": "Google Search Console", "icon": "search",
         "description": "Verify your site and submit your sitemap so Google indexes new pages quickly."},
        {"name": "Meta Pixel & Microsoft Clarity", "icon": "target",
         "description": "Measure Facebook and Instagram ads and see how visitors use your pages."},
        {"name": "reCAPTCHA & Cloudflare Turnstile", "icon": "shield-check",
         "description": "Keep spam out of your contact and appointment forms."},
    ],
    "cms_migration_steps": [
        {"title": "Audit your current website",
         "description": "We list every page, article and image, and note which URLs already bring in traffic."},
        {"title": "Move your content",
         "description": "Pages, blog posts, doctor profiles and images are rebuilt on CuraCMS and checked for accuracy."},
        {"title": "Preserve your rankings",
         "description": "Old URLs are 301-redirected to their new pages and SEO titles and descriptions carried over."},
        {"title": "Switch over with no downtime",
         "description": "We point your domain to CuraCMS once you approve the new site, and submit the new sitemap to Google."},
    ],
    "cms_security": [
        {"title": "HTTPS everywhere", "icon": "lock",
         "description": "Every CuraCMS website is served over SSL, so form submissions are encrypted in transit."},
        {"title": "Role-based access", "icon": "users",
         "description": "Give doctors, front-desk staff and marketers only the permissions they need."},
        {"title": "Verified admin logins", "icon": "shield-check",
         "description": "Admin sign-in is protected with strong password hashing and emailed verification codes."},
        {"title": "Spam-protected forms", "icon": "alert-circle",
         "description": "CAPTCHA on appointment and contact forms keeps fake enquiries out of your CRM."},
        {"title": "Your data stays yours", "icon": "database",
         "description": "Patient enquiries are stored securely and never shared with third parties."},
        {"title": "Managed updates", "icon": "refresh-cw",
         "description": "We maintain and update the platform — no plugins to patch, no outdated themes."},
    ],
}

# ── Screen tours ─────────────────────────────────────────────────────────────
# Each step is one real product screenshot plus the caption shown under the
# auto-playing "video" player (components/sections/product_player.html).

PRODUCT_FLOWS = {
    "curaos": [
        {"label": "Dashboard", "title": "Your whole clinic on one screen",
         "caption": "OPD visits, admissions, revenue and today's schedule — live, the moment you log in.",
         "image": "img/CuraOS/Hero/cura-os-dashboard.webp", "w": 840, "h": 693},
        {"label": "Appointments", "title": "Appointments & token queue",
         "caption": "Online bookings and walk-ins land in one queue. Every patient gets a token; no one waits blind.",
         "image": "img/CuraOS/Hero/cura-os-appointments.webp", "w": 840, "h": 693},
        {"label": "Billing", "title": "OPD billing in seconds",
         "caption": "Consults, lab tests and procedures in one GST-ready bill — paid by cash, UPI or card, receipt on WhatsApp.",
         "image": "img/CuraOS/Hero/cura-os-opd-billing.webp", "w": 844, "h": 685},
    ],
    "curalabs": [
        {"label": "Website", "title": "Your lab, online in days",
         "caption": "A fast, SEO-ready website with your full test menu, prices and branches — your digital front door.",
         "image": "img/CuraLabs/Hero/cura-labs-website.webp", "w": 1908, "h": 886},
        {"label": "Booking", "title": "Online booking & home collection",
         "caption": "Patients pick tests, choose a lab visit or a home-collection slot, and book without a phone call.",
         "image": "img/CuraLabs/Hero/cura-labs-booking.webp", "w": 1843, "h": 946},
        {"label": "Dashboard", "title": "Run every branch from one dashboard",
         "caption": "Appointments, revenue, leads and reports issued — for one lab or a multi-branch network.",
         "image": "img/CuraLabs/Hero/cura-labs-dashboard.webp", "w": 1896, "h": 876},
        {"label": "Reports", "title": "Secure report delivery",
         "caption": "Patients download verified reports securely — and get notified on WhatsApp and SMS the moment they're ready.",
         "image": "img/CuraLabs/Secure Report Download.webp", "w": 1200, "h": 615},
    ],
    "curacms": [
        {"label": "Website", "title": "A professional clinic website",
         "caption": "Doctor profiles, treatments and clinic timings on a fast, mobile-first site under your own domain.",
         "image": "img/CuraCms/Front_Pages/index-hero-section.png", "w": 1918, "h": 889},
        {"label": "Bookings", "title": "24/7 online appointments",
         "caption": "Patients book from any page; every request lands in your dashboard for one-click confirmation.",
         "image": "img/CuraCms/Admin_Panel/appointment-module.webp", "w": 1000, "h": 456},
        {"label": "Dashboard", "title": "Manage it all yourself",
         "caption": "Edit pages, publish health articles and track enquiries — no developer needed.",
         "image": "img/CuraCms/Hero/cura-cms-dashboard.webp", "w": 1902, "h": 724},
    ],
}


# ── Animated user journeys ───────────────────────────────────────────────────

JOURNEYS = {
    "curaos": {
        "eyebrow": "CuraOS · Patient journey",
        "title": "One visit, start to finish — without a single paper slip",
        "lead": "Follow a patient through a CuraOS clinic. Every hand-off is digital, so nothing gets lost between the front desk and the pharmacy.",
        "steps": [
            {"icon": "calendar", "role": "Patient", "title": "Books online",
             "description": "Picks a doctor and slot from your website or WhatsApp — confirmation arrives instantly."},
            {"icon": "user-check", "role": "Reception", "title": "Checks in & gets a token",
             "description": "ABHA-linked registration in seconds. The live queue shows who's next."},
            {"icon": "stethoscope", "role": "Doctor", "title": "Consults with full history",
             "description": "Past visits, reports and allergies on one screen. E-prescription in a few taps."},
            {"icon": "pill", "role": "Pharmacist", "title": "Dispenses the prescription",
             "description": "The prescription reaches the pharmacy counter digitally; stock updates itself."},
            {"icon": "receipt", "role": "Billing", "title": "Pays in one bill",
             "description": "Consult, tests and medicines in a single GST bill — cash, UPI or card."},
            {"icon": "bell", "role": "Follow-up", "title": "Gets reminded to return",
             "description": "Automatic WhatsApp reminders bring the patient back on the right day."},
        ],
    },
    "curalabs": {
        "eyebrow": "CuraLabs · Patient journey",
        "title": "From test booking to report — fully digital",
        "lead": "Here's how a patient experiences a CuraLabs-powered lab. Fewer calls for your team, faster answers for the patient.",
        "steps": [
            {"icon": "search", "role": "Patient", "title": "Finds your lab online",
             "description": "Searches a test on Google and lands on your test catalogue with prices and prep notes."},
            {"icon": "calendar", "role": "Patient", "title": "Books a test or home visit",
             "description": "Chooses a lab visit or a home-collection slot and pays online if you allow it."},
            {"icon": "home", "role": "Phlebotomist", "title": "Sample collected",
             "description": "Collection assigned to the right staff member and branch, tracked till it reaches the lab."},
            {"icon": "flask", "role": "Lab team", "title": "Processed & verified",
             "description": "Results entered, pathologist approves, and the report is locked and signed."},
            {"icon": "send", "role": "Patient", "title": "Report on WhatsApp",
             "description": "A secure link arrives on WhatsApp and SMS — with an AI summary in plain language."},
            {"icon": "refresh-cw", "role": "Lab", "title": "Comes back next time",
             "description": "Re-test reminders and health packages turn one-time visits into loyal patients."},
        ],
    },
}


# ── CuraOS (clinic & hospital management) ────────────────────────────────────

CURAOS = {
    "hero": {
        "eyebrow": "CuraOS · Clinic & Hospital Management",
        "title": "Make your clinic <span class=\"cs-grad-text\">digital</span>. Run it by the book.",
        "lead": "AI-powered clinic and hospital management that keeps every desk organised, standardised and within set guidelines — from the first appointment to the final bill. ABDM integrated.",
        "badges": ["ABDM integrated", "Unlimited staff logins", "Setup & training included"],
    },
    "overview": {
        "title": "Everything you need. Nothing you don't.",
        "lead": "Powerful features built for healthcare professionals — designed with doctors, receptionists and pharmacists so the software fits the way a clinic actually works.",
        "points": [
            {"icon": "zap", "title": "Fast at the front desk",
             "description": "Register, token and bill a patient in under a minute — even on a busy Monday."},
            {"icon": "shield-check", "title": "Standardised & compliant",
             "description": "Consistent records, audit trails and ABDM-ready health records across every doctor."},
            {"icon": "building", "title": "Clinics to hospitals",
             "description": "Start with one doctor; add departments, IPD beds and branches as you grow."},
        ],
    },
    "ai_features": {
        "title": "AI that does the paperwork for you",
        "lead": "Built-in assistants that save your team hours every week — no extra tools, no extra cost.",
        "items": [
            {"icon": "mic", "tag": "Voice & text", "title": "Report summaries",
             "description": "Upload a lab report and get a plain-language summary the doctor can read — or listen to — in seconds. Highlights abnormal values first.",
             "demo": ["HbA1c 7.8% — above target", "Lipid profile: LDL borderline high", "Suggest: review diabetic medication"]},
            {"icon": "package", "tag": "Pharmacy", "title": "Smart inventory list",
             "description": "Auto-generated purchase lists from your pharmacy stock: medicines running low, batches reaching expiry and fast movers to reorder.",
             "demo": ["Paracetamol 650 — 12 strips left", "Amoxicillin batch B23 — expires in 21 days", "Reorder list ready · 18 items"]},
            {"icon": "file-text", "tag": "Consultation", "title": "Smart prescriptions",
             "description": "Favourite templates, dosage suggestions and the patient's history alongside, so prescriptions are faster and more consistent.",
             "demo": ["Template: Viral fever (adult)", "History: allergic to sulfa drugs", "Rx sent to pharmacy counter"]},
        ],
    },
    "roles": {
        "title": "Every staff member gets unlimited access",
        "lead": "No per-user fees. Give everyone from the receptionist to the pharmacist their own login, with exactly the permissions their role needs.",
        "items": [
            {"icon": "user-check", "title": "Receptionist", "description": "Registration, tokens, appointments"},
            {"icon": "stethoscope", "title": "Doctor", "description": "EMR, prescriptions, AI summaries"},
            {"icon": "heart", "title": "Nurse", "description": "Vitals, IPD charts, bed status"},
            {"icon": "flask", "title": "Lab technician", "description": "Sample tracking, results entry"},
            {"icon": "pill", "title": "Pharmacist", "description": "Dispensing, stock, expiry alerts"},
            {"icon": "receipt", "title": "Billing & accounts", "description": "OPD/IPD bills, claims, revenue"},
            {"icon": "bar-chart", "title": "Admin / Owner", "description": "Reports, staff, settings"},
        ],
    },
    "modules": [
        {"icon": "calendar", "title": "Appointments & Queue", "description": "Online booking, walk-ins, live token display."},
        {"icon": "folder", "title": "Patient EHR", "description": "Visits, vitals, reports and documents per patient."},
        {"icon": "file-text", "title": "E-Prescription", "description": "Templates, drug database, print or WhatsApp."},
        {"icon": "receipt", "title": "OPD Billing & POS", "description": "GST bills, packages, cash/UPI/card tenders."},
        {"icon": "pill", "title": "Pharmacy", "description": "Dispensing, batches, expiry and purchase orders."},
        {"icon": "flask", "title": "Diagnostics & Lab", "description": "Test orders, samples and results in-house."},
        {"icon": "building", "title": "IPD & Beds", "description": "Admissions, bed board, discharge summaries."},
        {"icon": "credit-card", "title": "Revenue & Claims", "description": "TPA/insurance claims and daily collections."},
        {"icon": "link", "title": "ABDM Integration", "description": "ABHA creation, linking and health record sharing."},
        {"icon": "bell", "title": "WhatsApp & SMS", "description": "Reminders, receipts and follow-ups, automated."},
        {"icon": "users", "title": "Staff & Roles", "description": "Unlimited users with role-based permissions."},
        {"icon": "bar-chart", "title": "Reports & Analytics", "description": "Footfall, revenue and doctor performance."},
    ],
    "testimonial_products": ["CuraOS"],
}


# ── CuraLabs (pathology lab digital experience platform) ─────────────────────

CURALABS = {
    "hero": {
        "eyebrow": "CuraLabs · Digital Experience Platform for Labs",
        "title": "Give your lab the digital presence of a <span class=\"cs-grad-text\">large franchise</span>.",
        "lead": "AI-based digital experience platform for every scale of lab — from a single collection centre to a multi-branch network. Online bookings, home collection and instant reports, under your own brand.",
        "badges": ["Single to multi-branch", "Your brand, your domain", "Live in 7–14 days"],
    },
    "overview": {
        "title": "Everything your lab needs to compete online",
        "lead": "Patients now search, compare and book tests on their phones. CuraLabs puts your lab right where they're looking — and standardises the experience across every branch.",
        "points": [
            {"icon": "globe", "title": "Digital presence, done for you",
             "description": "A fast lab website with your full test catalogue, packages and branch pages, ready for Google."},
            {"icon": "award", "title": "Franchise-grade standards",
             "description": "The same booking flow, report format and patient communication across every branch."},
            {"icon": "trending-up", "title": "Grow repeat business",
             "description": "Reminders, health packages and lead tracking turn one-time tests into loyal patients."},
        ],
    },
    "ai_features": {
        "title": "AI that works behind your counter",
        "lead": "Built-in assistants that make reports easier to understand and keep your lab stocked.",
        "items": [
            {"icon": "mic", "tag": "Voice & text", "title": "Report summaries for patients",
             "description": "Every report can carry a plain-language AI summary — as text or a short voice note — so patients understand results before they call.",
             "demo": ["Vitamin D: 14 ng/mL — deficient", "Thyroid profile within normal range", "Consult your doctor about vitamin D"]},
            {"icon": "package", "tag": "Inventory", "title": "Reagent & consumable inventory",
             "description": "Auto-generated lists of kits running low, reagents nearing expiry and items to reorder — per branch.",
             "demo": ["CBC reagent kit — 2 left", "HbA1c kits expire in 14 days", "Branch 3 reorder list · 9 items"]},
            {"icon": "message-circle", "tag": "Patient care", "title": "24/7 booking assistant",
             "description": "An AI chat assistant on your website answers test prep, timing and price questions, and books the test.",
             "demo": ["\"Do I need to fast for lipid profile?\"", "Yes — 10–12 hours. Book 7am slot?", "Home collection booked ✓"]},
        ],
    },
    "roles": {
        "title": "Every staff member gets unlimited access",
        "lead": "No per-user fees. Front desk, phlebotomists, technicians and pathologists all get their own login and role.",
        "items": [
            {"icon": "user-check", "title": "Front desk", "description": "Bookings, walk-ins, payments"},
            {"icon": "home", "title": "Phlebotomist", "description": "Home collection routes & slots"},
            {"icon": "flask", "title": "Lab technician", "description": "Samples and results entry"},
            {"icon": "award", "title": "Pathologist", "description": "Review, approve and sign reports"},
            {"icon": "headphones", "title": "Customer support", "description": "Leads, calls and follow-ups"},
            {"icon": "building", "title": "Branch manager", "description": "Branch performance & stock"},
            {"icon": "bar-chart", "title": "Owner", "description": "All branches, revenue, reports"},
        ],
    },
    "modules": [
        {"icon": "globe", "title": "Lab Website", "description": "Branded, SEO-ready site on your own domain."},
        {"icon": "list", "title": "Digital Test Catalogue", "description": "Tests, packages, prices and prep instructions."},
        {"icon": "calendar", "title": "Online Booking", "description": "Lab visits booked 24/7 without phone calls."},
        {"icon": "home", "title": "Home Collection", "description": "Slots, pin-code coverage and staff assignment."},
        {"icon": "download", "title": "Secure Reports", "description": "OTP-protected report downloads for patients."},
        {"icon": "bell", "title": "WhatsApp & SMS Alerts", "description": "Booking, collection and report-ready updates."},
        {"icon": "layers", "title": "Multi-Branch", "description": "Branch-wise menus, pricing and dashboards."},
        {"icon": "users", "title": "Patient CRM & Leads", "description": "Every enquiry tracked until it converts."},
        {"icon": "package", "title": "Inventory", "description": "Reagents and consumables with expiry alerts."},
        {"icon": "file-text", "title": "Blog & Health Content", "description": "Rank for the tests patients search for."},
        {"icon": "bar-chart", "title": "Analytics", "description": "Bookings, revenue and lead sources."},
        {"icon": "shield-check", "title": "Roles & Security", "description": "Unlimited users, role-based access, SSL."},
    ],
    "testimonial_products": ["CuraLabs"],
}


PAGE_CONTENT = {"curacms": CURACMS, "curaos": CURAOS, "curalabs": CURALABS}


def get_page_content(slug: str) -> dict:
    """Extra template context for a product detail page (``{}`` if none)."""
    content = dict(PAGE_CONTENT.get(slug, {}))
    content["flow"] = PRODUCT_FLOWS.get(slug, [])
    content["journey"] = JOURNEYS.get(slug)
    return content
