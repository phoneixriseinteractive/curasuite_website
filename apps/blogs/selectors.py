"""CuraSuite — Blogs Selectors"""
from django.db.models import Prefetch, QuerySet
from .models import Blog, BlogAuthor, BlogCategory, BlogComment, BlogReaction, BlogTag


def get_published_blogs(limit: int = None) -> QuerySet:
    qs = Blog.objects.select_related("author", "author_profile", "category").prefetch_related("tags").order_by("-published_at")
    return qs[:limit] if limit else qs

def get_blog_by_slug(slug: str) -> Blog | None:
    return Blog.objects.select_related("author", "author_profile", "category").prefetch_related("tags").filter(slug=slug).first()

def get_featured_blogs(limit: int = 3) -> QuerySet:
    return Blog.objects.filter(is_featured=True).select_related("author", "author_profile", "category")[:limit]

def get_blogs_by_category(category_slug: str) -> QuerySet:
    return Blog.objects.filter(category__slug=category_slug).select_related("author", "author_profile", "category").order_by("-published_at")

def get_blogs_by_tag(tag_slug: str) -> QuerySet:
    return Blog.objects.filter(tags__slug=tag_slug).select_related("author", "author_profile", "category").order_by("-published_at")

def get_related_blogs(blog: Blog, limit: int = 3) -> QuerySet:
    qs = Blog.objects.exclude(pk=blog.pk)
    if blog.category:
        qs = qs.filter(category=blog.category)
    return qs.order_by("-published_at")[:limit]

def get_all_categories() -> QuerySet:
    return BlogCategory.objects.filter(is_active=True).order_by("sort_order")

def get_all_tags() -> QuerySet:
    return BlogTag.objects.order_by("name")

def get_tag_by_slug(slug: str) -> BlogTag | None:
    return BlogTag.objects.filter(slug=slug).first()

TAG_CLOUD_LEVELS = 5


def get_tag_cloud() -> list[dict]:
    """Tags used by at least one published post, alphabetical, each with its post count
    and a size level from 1 (least used) to TAG_CLOUD_LEVELS (most used)."""
    from django.db.models import Count, Q
    tags = list(
        BlogTag.objects
        .annotate(post_count=Count("posts", filter=Q(posts__in=Blog.objects.all()), distinct=True))
        .filter(post_count__gt=0)
        .order_by("name")
    )
    if not tags:
        return []
    low = min(t.post_count for t in tags)
    high = max(t.post_count for t in tags)
    span = high - low
    middle = (TAG_CLOUD_LEVELS + 1) // 2
    return [
        {"tag": t, "count": t.post_count,
         "level": middle if not span else 1 + round((t.post_count - low) * (TAG_CLOUD_LEVELS - 1) / span)}
        for t in tags
    ]

def get_approved_comments(blog: Blog) -> QuerySet:
    return BlogComment.objects.filter(blog=blog, status=BlogComment.Status.APPROVED).order_by("created_at")

def get_active_authors() -> QuerySet:
    """Author profiles selectable on the blog form (soft-deleted ones excluded)."""
    return BlogAuthor.objects.order_by("sort_order", "name")

def get_authors_for_admin() -> QuerySet:
    from django.db.models import Count, Q
    return (BlogAuthor.objects
            .annotate(post_count=Count("posts", filter=Q(posts__deleted_at__isnull=True)))
            .order_by("sort_order", "name"))

def get_visitor_reaction(blog: Blog, visitor_id: str | None) -> BlogReaction | None:
    """This visitor's like/rating on the post, if any."""
    if not visitor_id:
        return None
    return BlogReaction.objects.filter(blog=blog, visitor_id=visitor_id).first()

def get_pending_comment_count() -> int:
    return BlogComment.objects.filter(status=BlogComment.Status.PENDING).count()
