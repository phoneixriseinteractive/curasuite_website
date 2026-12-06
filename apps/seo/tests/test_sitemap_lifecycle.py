"""
CuraSuite — sitemap.xml follows publishing automatically.

/sitemap.xml is built from the database on every request (apps/seo/sitemaps.py), so
anything published in /manage/ appears straight away, and unpublishing or deleting it
takes it out again. These tests drive the real admin actions end to end.
"""
from django.contrib.auth import get_user_model
from django.test import TestCase
from django.urls import reverse

from apps.blogs.models import Blog, BlogCategory
from apps.pages.models import Page
from apps.products.models import Product
from apps.seo.services import upsert_seo_metadata

SITE = "https://curasuite.app"


class SitemapLifecycleTest(TestCase):
    def setUp(self):
        self.client.force_login(get_user_model().objects.create_user(
            email="editor@example.com", password="pw-12345678", is_staff=True,
        ))

    def in_sitemap(self, path):
        resp = self.client.get("/sitemap.xml")
        self.assertEqual(resp.status_code, 200)
        return f"<loc>{SITE}{path}</loc>" in resp.content.decode()

    def test_page_added_on_publish_and_removed_on_unpublish_and_delete(self):
        self.client.post(reverse("admin_panel:page_create"), {
            "title": "Telemedicine", "content": "<p>x</p>", "show_in_sitemap": "on",
        })
        page = Page.all_objects.get(title="Telemedicine")
        path = page.get_absolute_url()
        edit = reverse("admin_panel:page_edit", args=[page.pk])
        form = {"title": "Telemedicine", "content": "<p>x</p>", "show_in_sitemap": "on"}

        self.assertFalse(self.in_sitemap(path), "a draft must not be listed")
        self.client.post(edit, {**form, "action": "publish"})
        self.assertTrue(self.in_sitemap(path))
        self.client.post(edit, {**form, "action": "unpublish"})
        self.assertFalse(self.in_sitemap(path))
        self.client.post(edit, {**form, "action": "publish"})
        self.client.post(reverse("admin_panel:page_delete", args=[page.pk]))
        self.assertFalse(self.in_sitemap(path))

    def test_publish_straight_from_the_new_page_screen(self):
        self.client.post(reverse("admin_panel:page_create"), {
            "title": "Home visits", "content": "<p>x</p>", "show_in_sitemap": "on", "action": "publish",
        })
        page = Page.all_objects.get(title="Home visits")
        self.assertEqual(page.status, "published")
        self.assertTrue(self.in_sitemap(page.get_absolute_url()))

    def test_save_draft_on_the_new_page_screen_stays_out(self):
        self.client.post(reverse("admin_panel:page_create"), {
            "title": "Drafty", "content": "<p>x</p>", "show_in_sitemap": "on", "action": "save",
        })
        page = Page.all_objects.get(title="Drafty")
        self.assertEqual(page.status, "draft")
        self.assertFalse(self.in_sitemap(page.get_absolute_url()))

    def test_page_left_out_when_sitemap_box_unticked_or_noindex(self):
        self.client.post(reverse("admin_panel:page_create"), {"title": "Careers", "content": "<p>x</p>"})
        page = Page.all_objects.get(title="Careers")
        self.client.post(reverse("admin_panel:page_edit", args=[page.pk]),
                         {"title": "Careers", "content": "<p>x</p>", "action": "publish"})
        self.assertFalse(self.in_sitemap(page.get_absolute_url()))

        Page.all_objects.filter(pk=page.pk).update(show_in_sitemap=True)
        self.assertTrue(self.in_sitemap(page.get_absolute_url()))
        upsert_seo_metadata(page, robots="noindex, follow")
        self.assertFalse(self.in_sitemap(page.get_absolute_url()))

    def test_blog_post_and_its_category_follow_publishing(self):
        category = BlogCategory.all_objects.create(name="Telehealth", slug="telehealth")
        self.client.post(reverse("admin_panel:blog_create"), {
            "title": "Video consults", "excerpt": "Ex.", "content": "<p>x</p>",
            "category": str(category.pk), "action": "publish",
        })
        blog = Blog.all_objects.get(title="Video consults")
        self.assertEqual(blog.status, "published")
        post, cat = blog.get_absolute_url(), category.get_absolute_url()
        self.assertTrue(self.in_sitemap(post))
        self.assertTrue(self.in_sitemap(cat), "a category appears with its first published post")

        edit = reverse("admin_panel:blog_edit", args=[blog.pk])
        form = {"title": "Video consults", "excerpt": "Ex.", "content": "<p>x</p>", "category": str(category.pk)}
        self.client.post(edit, {**form, "action": "unpublish"})
        self.assertFalse(self.in_sitemap(post))
        self.assertFalse(self.in_sitemap(cat), "an empty category drops out")

        self.client.post(edit, {**form, "action": "publish"})
        self.assertTrue(self.in_sitemap(post))
        self.client.post(reverse("admin_panel:blog_delete", args=[blog.pk]))
        self.assertFalse(self.in_sitemap(post))
        self.assertFalse(self.in_sitemap(cat))

    def test_product_follows_publishing(self):
        product = Product.all_objects.create(key="curatele", name="CuraTele", slug="curatele",
                                             short_description="x", status="draft")
        path = product.get_absolute_url()
        self.assertFalse(self.in_sitemap(path))
        self.client.post(reverse("admin_panel:product_edit", args=[product.pk]), {"action": "publish"})
        self.assertTrue(self.in_sitemap(path))
        product.refresh_from_db()
        product.unpublish()
        self.assertFalse(self.in_sitemap(path))
