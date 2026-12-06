"""CuraSuite — blog listing tag cloud (sidebar), sized by how many published posts use each tag."""
from django.test import TestCase
from django.urls import reverse

from apps.blogs.models import Blog, BlogTag
from apps.blogs.selectors import TAG_CLOUD_LEVELS, get_tag_cloud
from apps.blogs.services import create_blog


def post(title, tags, publish=True):
    blog = create_blog(title=title, content="<p>x</p>", excerpt="Ex.")
    blog.tags.set(tags)
    if publish:
        blog.publish()
    return blog


class TagCloudTest(TestCase):
    def setUp(self):
        self.seo, self.abdm, self.labs, self.unused = (
            BlogTag.objects.create(name=n) for n in ("SEO", "ABDM", "Labs", "Unused"))
        post("One", [self.seo, self.abdm, self.labs])
        post("Two", [self.seo, self.abdm])
        post("Three", [self.seo])
        post("Four", [self.seo])
        post("Draft", [self.labs, self.unused], publish=False)
        Blog.all_objects.get(title="Four").soft_delete()

    def cloud(self):
        return {t["tag"].name: (t["count"], t["level"]) for t in get_tag_cloud()}

    def test_counts_only_published_posts_and_scales_levels(self):
        # SEO 3 (the deleted post doesn't count), ABDM 2, Labs 1 (its draft doesn't count).
        self.assertEqual(self.cloud(), {"SEO": (3, TAG_CLOUD_LEVELS), "ABDM": (2, 3), "Labs": (1, 1)})

    def test_alphabetical_and_hides_unused_tags(self):
        self.assertEqual([t["tag"].name for t in get_tag_cloud()], ["ABDM", "Labs", "SEO"])

    def test_equal_counts_get_the_middle_size(self):
        Blog.all_objects.filter(title__in=["One", "Two", "Three"]).delete()
        post("Solo", [self.seo, self.abdm])
        self.assertEqual(set(self.cloud().values()), {(1, 3)})

    def test_empty_when_no_tags_used(self):
        Blog.all_objects.all().delete()
        self.assertEqual(get_tag_cloud(), [])
        resp = self.client.get(reverse("blogs:list"))
        self.assertNotContains(resp, "cs-tagcloud")
        self.assertContains(resp, "cs-blayout--solo")

    def test_sidebar_on_listing_category_and_tag_pages(self):
        for url in (reverse("blogs:list"), reverse("blogs:category", args=["news"]),
                    reverse("blogs:tag", args=[self.seo.slug])):
            resp = self.client.get(url)
            self.assertContains(resp, 'class="cs-tagcloud"')
            self.assertContains(resp, f'cs-tagcloud__tag--{TAG_CLOUD_LEVELS}')
            self.assertContains(resp, 'title="3 posts"')
            self.assertNotContains(resp, ">Unused<")
        resp = self.client.get(reverse("blogs:tag", args=[self.seo.slug]))
        self.assertContains(resp, 'aria-current="page" title="3 posts"')
        self.assertContains(resp, '</span>SEO</h1>')
