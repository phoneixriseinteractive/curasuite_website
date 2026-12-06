"""CuraSuite — Blog engagement (likes, ratings, comments, info panel) and admin form defaults"""
import shutil
import tempfile

from django.contrib.auth import get_user_model
from django.test import TestCase, override_settings
from django.urls import reverse

from apps.blogs.models import Blog, BlogComment, BlogReaction
from apps.blogs.services import create_blog, rate_blog, toggle_like
from apps.blogs.tests.test_featured_image import make_png
from apps.blogs.views import VISITOR_COOKIE
from apps.seo.selectors import get_seo_for_object

TMP_MEDIA = tempfile.mkdtemp()
HX = {"HTTP_HX_REQUEST": "true"}


def published_post(title="Engage", **kwargs):
    blog = create_blog(title=title, content="<p>Body text</p>", excerpt="Ex.", **kwargs)
    blog.publish()
    return blog


class ReactionServiceTest(TestCase):
    def setUp(self):
        self.blog = published_post()

    def test_like_toggles_and_counts_once_per_visitor(self):
        toggle_like(self.blog, "a" * 32)
        toggle_like(self.blog, "b" * 32)
        self.assertEqual(Blog.objects.get(pk=self.blog.pk).like_count, 2)
        toggle_like(self.blog, "a" * 32)  # un-like
        self.assertEqual(Blog.objects.get(pk=self.blog.pk).like_count, 1)

    def test_rating_average_and_rerate(self):
        rate_blog(self.blog, "a" * 32, 5)
        rate_blog(self.blog, "b" * 32, 2)
        rate_blog(self.blog, "b" * 32, 4)  # changes their vote, not a new one
        blog = Blog.objects.get(pk=self.blog.pk)
        self.assertEqual((blog.rating_count, blog.rating_total, blog.rating_average), (2, 9, 4.5))

    def test_rating_out_of_range_rejected(self):
        for bad in (0, 6):
            with self.assertRaises(ValueError):
                rate_blog(self.blog, "a" * 32, bad)
        self.assertFalse(BlogReaction.objects.exists())


class PublicEngagementViewsTest(TestCase):
    def setUp(self):
        self.blog = published_post()

    def test_detail_shows_info_panel_and_after_content_sections(self):
        resp = self.client.get(self.blog.get_absolute_url())
        self.assertContains(resp, 'class="cs-binfo"')
        for anchor in ('id="reactions"', 'id="comments"'):
            self.assertContains(resp, anchor)
        self.assertEqual(Blog.objects.get(pk=self.blog.pk).view_count, 1)

    def test_listing_cards_show_info_panel(self):
        resp = self.client.get(reverse("blogs:list"))
        self.assertContains(resp, "cs-binfo--sm")

    def test_like_sets_visitor_cookie_and_counts(self):
        url = reverse("blogs:like", args=[self.blog.slug])
        resp = self.client.post(url, **HX)
        self.assertEqual(resp.status_code, 200)
        self.assertIn(VISITOR_COOKIE, resp.cookies)
        self.assertContains(resp, "cs-like is-on")
        self.client.post(url, **HX)  # same browser → toggles off
        self.assertEqual(Blog.objects.get(pk=self.blog.pk).like_count, 0)

    def test_rate_and_ignore_garbage(self):
        url = reverse("blogs:rate", args=[self.blog.slug])
        self.client.post(url, {"rating": "4"}, **HX)
        resp = self.client.post(url, {"rating": "nope"}, **HX)
        self.assertEqual(resp.status_code, 200)
        self.assertContains(resp, "You rated this 4 stars")

    def test_non_htmx_post_redirects_back(self):
        resp = self.client.post(reverse("blogs:like", args=[self.blog.slug]))
        self.assertRedirects(resp, self.blog.get_absolute_url() + "#reactions", fetch_redirect_response=False)

    def test_get_not_allowed(self):
        self.assertEqual(self.client.get(reverse("blogs:like", args=[self.blog.slug])).status_code, 405)

    def test_comment_is_held_for_moderation(self):
        resp = self.client.post(reverse("blogs:comment", args=[self.blog.slug]), {
            "author_name": "Asha", "author_email": "asha@example.com", "content": "Very useful!",
        }, **HX)
        self.assertContains(resp, "will appear here once it")
        c = BlogComment.objects.get()
        self.assertEqual(c.status, BlogComment.Status.PENDING)
        self.assertNotContains(self.client.get(self.blog.get_absolute_url()), "Very useful!")

    def test_comment_validation_errors_render_with_200(self):
        resp = self.client.post(reverse("blogs:comment", args=[self.blog.slug]),
                                {"author_name": "", "author_email": "bad", "content": "x"}, **HX)
        self.assertEqual(resp.status_code, 200)
        self.assertContains(resp, "cs-ferr")
        self.assertFalse(BlogComment.objects.exists())

    def test_honeypot_comment_dropped_silently(self):
        resp = self.client.post(reverse("blogs:comment", args=[self.blog.slug]), {
            "author_name": "Bot", "author_email": "bot@example.com", "content": "spam spam", "website": "x.test",
        }, **HX)
        self.assertContains(resp, "will appear here once it")
        self.assertFalse(BlogComment.objects.exists())

    def test_comments_closed(self):
        Blog.all_objects.filter(pk=self.blog.pk).update(allow_comments=False)
        self.client.post(reverse("blogs:comment", args=[self.blog.slug]), {
            "author_name": "Asha", "author_email": "asha@example.com", "content": "Hello there",
        }, **HX)
        self.assertFalse(BlogComment.objects.exists())

    def test_approved_comment_shown(self):
        BlogComment.objects.create(blog=self.blog, author_name="Ravi", author_email="r@example.com",
                                   content="Approved words", status=BlogComment.Status.APPROVED)
        self.assertContains(self.client.get(self.blog.get_absolute_url()), "Approved words")

    def test_unpublished_post_reactions_404(self):
        draft = create_blog(title="Draft", content="<p>x</p>", excerpt="Ex.")
        self.assertEqual(self.client.post(reverse("blogs:like", args=[draft.slug])).status_code, 404)


@override_settings(MEDIA_ROOT=TMP_MEDIA)
class AdminBlogFormDefaultsTest(TestCase):
    @classmethod
    def tearDownClass(cls):
        super().tearDownClass()
        shutil.rmtree(TMP_MEDIA, ignore_errors=True)

    def setUp(self):
        self.user = get_user_model().objects.create_user(
            email="staff@example.com", password="pw-12345678", is_staff=True,
        )
        self.client.force_login(self.user)

    def test_create_defaults_schema_og_title_and_alt(self):
        self.client.post(reverse("admin_panel:blog_create"), {
            "title": "Defaults post", "excerpt": "Ex.", "content": "<p>x</p>",
            "featured_image": make_png(), "featured_image_alt": "", "og_title": "", "schema_type": "",
        })
        blog = Blog.all_objects.get(title="Defaults post")
        seo = get_seo_for_object(blog)
        self.assertEqual(seo.schema_type, "BlogPosting")
        self.assertEqual(seo.og_title, "Defaults post")
        self.assertEqual(blog.featured_image_alt, "Defaults post")

    def test_create_with_og_image(self):
        self.client.post(reverse("admin_panel:blog_create"), {
            "title": "OG post", "excerpt": "Ex.", "content": "<p>x</p>", "og_image": make_png("og.png"),
        })
        seo = get_seo_for_object(Blog.all_objects.get(title="OG post"))
        self.assertTrue(seo.og_image.name.startswith("seo/og/"))

    def test_edit_saves_seo_and_can_remove_og_image(self):
        blog = create_blog(title="Edit SEO", content="<p>x</p>", excerpt="Ex.")
        url = reverse("admin_panel:blog_edit", args=[blog.pk])
        base = {"title": "Edit SEO", "excerpt": "Ex.", "content": "<p>x</p>"}
        self.client.post(url, {**base, "meta_description": "Fresh description", "og_image": make_png("og.png")})
        seo = get_seo_for_object(blog)
        self.assertEqual(seo.meta_description, "Fresh description")
        self.assertTrue(seo.og_image)
        self.client.post(url, {**base, "meta_description": "", "remove_og_image": "on"})
        seo.refresh_from_db()
        self.assertEqual(seo.meta_description, "")
        self.assertFalse(seo.og_image)

    def test_edit_can_clear_all_tags(self):
        from apps.blogs.models import BlogTag
        blog = create_blog(title="Tagged", content="<p>x</p>", excerpt="Ex.")
        blog.tags.add(BlogTag.objects.create(name="ABDM"))
        self.client.post(reverse("admin_panel:blog_edit", args=[blog.pk]),
                         {"title": "Tagged", "excerpt": "Ex.", "content": "<p>x</p>"})
        self.assertFalse(blog.tags.exists())

    def test_form_preselects_blog_posting_and_has_autosave(self):
        resp = self.client.get(reverse("admin_panel:blog_create"))
        self.assertContains(resp, 'value="BlogPosting" selected')
        self.assertContains(resp, 'name="og_image"')
        self.assertContains(resp, 'data-draft-key="cs-blog-draft:new"')
        self.assertContains(resp, "admin_blog_form.js")

    def test_blog_module_shortcuts_on_every_blog_page(self):
        BlogComment.objects.create(blog=published_post(), author_name="A", author_email="a@example.com", content="hi")
        for name in ("blogs_list", "blog_create", "blog_comments", "blog_authors",
                     "blog_author_create", "blog_categories"):
            resp = self.client.get(reverse(f"admin_panel:{name}"))
            self.assertContains(resp, "adm-blog-nav", msg_prefix=name)
            self.assertContains(resp, reverse("admin_panel:blog_comments"), msg_prefix=name)
            self.assertContains(resp, "adm-badge-amber", msg_prefix=name)  # 1 pending comment
