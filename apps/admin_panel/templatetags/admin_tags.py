"""CuraSuite — Admin Panel Template Tags"""
from django import template
register = template.Library()

STATUS_BADGE_MAP = {
    # Lead statuses
    "new":            "blue",
    "contacted":      "amber",
    "qualified":      "amber",
    "demo_scheduled": "amber",
    "proposal_sent":  "default",
    "negotiation":    "default",
    "won":            "green",
    "lost":           "red",
    "unqualified":    "default",
    # Newsletter
    "confirmed":      "green",
    "pending":        "amber",
    "unsubscribed":   "default",
    "bounced":        "red",
    # Blog / Page
    "published":      "green",
    "draft":          "default",
    "review":         "amber",
    "archived":       "default",
    # Demo
    "confirmed":      "green",
    "completed":      "green",
    "cancelled":      "red",
    "no_show":        "red",
}

@register.inclusion_tag("admin_panel/components/badge.html")
def status_badge(status, label=None):
    color = STATUS_BADGE_MAP.get(status, "default")
    return {"color": color, "label": label or status.replace("_", " ").title()}


@register.inclusion_tag("admin_panel/blogs/_nav.html")
def blog_admin_nav(current=""):
    """Shortcut buttons shared by every page of the blog module (posts, comments,
    authors, categories & tags, new post). `current` marks the page being viewed."""
    from apps.blogs.selectors import get_pending_comment_count
    return {"current": current, "pending_comments": get_pending_comment_count()}
