"""CuraSuite — Blogs Views"""
import uuid

from django.core.paginator import Paginator
from django.http import Http404
from django.shortcuts import redirect, render
from django.views.decorators.http import require_POST

from apps.seo.schema import blog_nodes
from apps.seo.selectors import get_seo_for_object

from .forms import BlogCommentForm
from .selectors import (
    get_all_categories, get_approved_comments, get_blog_by_slug,
    get_blogs_by_category, get_blogs_by_tag, get_featured_blogs,
    get_published_blogs, get_related_blogs, get_tag_by_slug, get_tag_cloud,
    get_visitor_reaction,
)

# Anonymous visitor id, so each browser can like / rate a post once.
VISITOR_COOKIE = "cs_vid"
VISITOR_COOKIE_AGE = 60 * 60 * 24 * 730  # two years


def _visitor_id(request) -> str | None:
    vid = request.COOKIES.get(VISITOR_COOKIE, "")
    return vid if len(vid) == 32 and vid.isalnum() else None


def _with_visitor_cookie(request, response, vid: str):
    if request.COOKIES.get(VISITOR_COOKIE) != vid:
        response.set_cookie(VISITOR_COOKIE, vid, max_age=VISITOR_COOKIE_AGE,
                            httponly=True, samesite="Lax", secure=request.is_secure())
    return response


def _get_post_or_404(slug: str):
    blog = get_blog_by_slug(slug)
    if not blog:
        raise Http404(f"Blog post '{slug}' not found.")
    return blog


def blog_list(request):
    blogs = get_published_blogs()
    paginator = Paginator(blogs, 12)
    page = paginator.get_page(request.GET.get("page", 1))
    return render(request, "blogs/blog_list.html", {
        "blogs": page, "featured": get_featured_blogs(),
        "categories": get_all_categories(), "tag_cloud": get_tag_cloud(),
    })


def blog_detail(request, slug: str):
    blog = _get_post_or_404(slug)
    blog.increment_view_count()
    blog.view_count += 1  # show the count including this visit
    seo = get_seo_for_object(blog)
    return render(request, "blogs/blog_detail.html", {
        "blog": blog,
        "related": get_related_blogs(blog),
        "comments": get_approved_comments(blog),
        "comment_form": BlogCommentForm(),
        "reaction": get_visitor_reaction(blog, _visitor_id(request)),
        "seo": seo,
        "schema_nodes": blog_nodes(blog, seo=seo),
    })


def _reactions_response(request, blog, vid):
    if request.headers.get("HX-Request") != "true":
        response = redirect(f"{blog.get_absolute_url()}#reactions")
    else:
        response = render(request, "blogs/partials/reactions.html", {
            "blog": blog, "reaction": get_visitor_reaction(blog, vid),
        })
    return _with_visitor_cookie(request, response, vid)


@require_POST
def blog_like(request, slug: str):
    from .services import toggle_like
    blog = _get_post_or_404(slug)
    vid = _visitor_id(request) or uuid.uuid4().hex
    toggle_like(blog, vid)
    return _reactions_response(request, blog, vid)


@require_POST
def blog_rate(request, slug: str):
    from .services import rate_blog
    blog = _get_post_or_404(slug)
    vid = _visitor_id(request) or uuid.uuid4().hex
    try:
        rate_blog(blog, vid, int(request.POST.get("rating", "")))
    except ValueError:
        pass  # ignore malformed ratings; just re-render the current state
    return _reactions_response(request, blog, vid)


@require_POST
def blog_comment(request, slug: str):
    from apps.integrations.services import verify_captcha
    from .services import submit_comment
    blog = _get_post_or_404(slug)
    form = BlogCommentForm(request.POST)
    submitted = False
    if not blog.allow_comments:
        form.add_error(None, "Comments are closed for this post.")
    elif form.is_valid():
        if not verify_captcha(request):
            form.add_error(None, "Captcha verification failed. Please try again.")
        else:
            if not form.is_spam:  # silently drop honeypot hits, but look successful
                submit_comment(
                    blog=blog,
                    author_name=form.cleaned_data["author_name"],
                    author_email=form.cleaned_data["author_email"],
                    content=form.cleaned_data["content"],
                    ip_address=request.META.get("REMOTE_ADDR"),
                )
            submitted, form = True, BlogCommentForm()
    if request.headers.get("HX-Request") != "true":
        return redirect(f"{blog.get_absolute_url()}#comments")
    # 200 even on errors: htmx does not swap 4xx responses.
    return render(request, "blogs/partials/comment_form.html",
                  {"blog": blog, "comment_form": form, "submitted": submitted})


def blog_category(request, slug: str):
    from .models import BlogCategory
    # Lenient lookup (not get_object_or_404): an unknown category slug should
    # still render the listing — just with no matching posts and no per-
    # category SEO override — rather than 404, matching prior behaviour.
    category = BlogCategory.objects.filter(slug=slug).first()
    blogs = get_blogs_by_category(slug)
    paginator = Paginator(blogs, 12)
    page = paginator.get_page(request.GET.get("page", 1))
    return render(request, "blogs/blog_list.html", {
        "blogs": page, "categories": get_all_categories(),
        "active_category_slug": slug, "active_category": category,
        "seo": get_seo_for_object(category) if category else None,
        "tag_cloud": get_tag_cloud(),
    })


def blog_tag(request, slug: str):
    blogs = get_blogs_by_tag(slug)
    paginator = Paginator(blogs, 12)
    page = paginator.get_page(request.GET.get("page", 1))
    return render(request, "blogs/blog_list.html", {
        "blogs": page, "active_tag_slug": slug,
        "active_tag": get_tag_by_slug(slug),
        "categories": get_all_categories(), "tag_cloud": get_tag_cloud(),
    })
