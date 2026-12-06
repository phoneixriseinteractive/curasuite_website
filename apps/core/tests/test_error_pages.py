"""Custom 404 / 500 pages (templates/404.html, templates/500.html)."""
from django.template.loader import render_to_string
from django.test import TestCase


class ErrorPagesTest(TestCase):
    def test_unknown_url_renders_branded_404(self):
        resp = self.client.get("/this-page-does-not-exist/")
        self.assertEqual(resp.status_code, 404)
        self.assertTemplateUsed(resp, "404.html")
        self.assertContains(resp, "Page not found", status_code=404)
        self.assertContains(resp, "/this-page-does-not-exist/", status_code=404)
        self.assertContains(resp, 'content="noindex, follow"', status_code=404)
        self.assertContains(resp, 'href="/products/curaos/"', status_code=404)
        self.assertContains(resp, "cs-header", status_code=404)  # full site chrome

    def test_404_escapes_the_requested_path(self):
        resp = self.client.get("/<script>alert(1)</script>/")
        self.assertEqual(resp.status_code, 404)
        self.assertNotContains(resp, "<script>alert(1)", status_code=404)

    def test_500_template_is_self_contained(self):
        html = render_to_string("500.html")  # rendered with no request, like Django's handler
        self.assertIn("Something went wrong", html)
        self.assertNotIn("{%", html)
