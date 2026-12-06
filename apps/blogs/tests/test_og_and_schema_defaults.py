"""CuraSuite — blog OG image / schema defaults and SEO title fallbacks."""
import importlib
import re
import shutil
import tempfile

from django.apps import apps as django_apps
from django.contrib.auth import get_user_model
from django.test import TestCase, override_settings
from django.urls import reverse

from apps.blogs.models import Blog
from apps.blogs.services import create_blog, set_featured_image
from apps.blogs.tests.test_featured_image import make_png
from apps.pages.models import Page
from apps.seo.selectors import get_seo_for_object
from apps.seo.services import set_og_image, upsert_seo_metadata

TMP_MEDIA = tempfile.mkdtemp()
OG_IMAGE = re.compile(r'<meta property="og:image" content="([^"]*)">')


def meta(html, prop):
    return re.search(rf'<meta property="og:{prop}" content="([^"]*)">', html).group(1)


@override_settings(MEDIA_ROOT=TMP_MEDIA)
class OgImageTest(TestCase):
    @classmethod
    def tearDownClass(cls):
        super().tearDownClass()
        shutil.rmtree(TMP_MEDIA, ignore_errors=True)

    def setUp(self):
        self.blog = create_blog(title="Share me", content="<p>x</p>", excerpt="Ex.")
        self.blog.publish()

    def og_image(self):
        return meta(self.client.get(self.blog.get_absolute_url()).content.decode(), "image")

    def test_falls_back_from_og_image_to_featured_image_to_share_image(self):
        self.assertTrue(self.og_image().endswith("/static/img/brand/og-default.png"))
        set_featured_image(self.blog, image=make_png("cover.png"))
        self.assertIn("/media/blogs/", self.og_image())
        set_og_image(self.blog, image=make_png("og.png"))
        self.assertIn("/media/seo/og/", self.og_image())
        self.assertTrue(self.og_image().startswith("http"))

    def test_every_page_has_an_og_image_and_posts_are_articles(self):
        home = self.client.get("/").content.decode()
        self.assertTrue(meta(home, "image").endswith("/static/img/brand/og-default.png"))
        self.assertEqual(meta(home, "type"), "website")
        post = self.client.get(self.blog.get_absolute_url()).content.decode()
        self.assertEqual(meta(post, "type"), "article")

    def test_admin_shows_featured_image_as_the_og_image_in_use(self):
        staff = get_user_model().objects.create_user(email="s@example.com", password="pw-12345678", is_staff=True)
        self.client.force_login(staff)
        set_featured_image(self.blog, image=make_png("cover.png"))
        self.blog.refresh_from_db()
        resp = self.client.get(reverse("admin_panel:blog_edit", args=[self.blog.pk]))
        self.assertContains(resp, f"fallback: '{self.blog.featured_image.url}'")
        self.assertContains(resp, "data-og-fallback")
        self.assertContains(resp, "$dispatch('featured-image-changed', preview)")


class SeoFallbackTest(TestCase):
    def test_blank_seo_title_and_description_fall_back(self):
        blog = create_blog(title="Plain post", content="<p>x</p>", excerpt="Short summary.")
        blog.publish()
        upsert_seo_metadata(blog, schema_type="BlogPosting", og_title="Plain post")  # what the admin saves
        html = self.client.get(blog.get_absolute_url()).content.decode()
        self.assertRegex(html, r"<title>Plain post \| [^<]+</title>")
        self.assertIn('<meta name="description" content="Short summary.">', html)

    def test_filled_seo_title_still_wins(self):
        blog = create_blog(title="Plain post", content="<p>x</p>", excerpt="Short summary.")
        blog.publish()
        upsert_seo_metadata(blog, seo_title="Custom title", meta_description="Custom description")
        html = self.client.get(blog.get_absolute_url()).content.decode()
        self.assertIn("<title>Custom title</title>", html)
        self.assertIn('<meta name="description" content="Custom description">', html)

    def test_cms_page_with_blank_seo_title(self):
        page = Page.all_objects.create(title="Careers", slug="careers", excerpt="Join us.",
                                       status="published")
        page.publish()
        upsert_seo_metadata(page, schema_type="WebPage")
        html = self.client.get("/careers/").content.decode()
        self.assertRegex(html, r"<title>Careers \| [^<]+</title>")
        self.assertIn('<meta name="description" content="Join us.">', html)


class BlogPostingMigrationTest(TestCase):
    def test_existing_posts_get_blogposting_but_explicit_types_are_kept(self):
        migration = importlib.import_module("apps.blogs.migrations.0004_default_blogposting_schema")
        no_seo = create_blog(title="No SEO", content="x", excerpt="x")
        blank = create_blog(title="Blank", content="x", excerpt="x")
        upsert_seo_metadata(blank, schema_type="")
        article = create_blog(title="Article", content="x", excerpt="x")
        upsert_seo_metadata(article, schema_type="Article", seo_title="Kept")

        migration.set_blogposting(django_apps, None)

        types = {b.title: get_seo_for_object(b).schema_type
                 for b in Blog.all_objects.filter(pk__in=[no_seo.pk, blank.pk, article.pk])}
        self.assertEqual(types, {"No SEO": "BlogPosting", "Blank": "BlogPosting", "Article": "Article"})
        self.assertEqual(get_seo_for_object(article).seo_title, "Kept")
