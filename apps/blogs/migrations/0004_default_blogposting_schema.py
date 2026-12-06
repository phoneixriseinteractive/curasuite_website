"""Give every existing blog post the BlogPosting schema type.

Posts whose SEO schema is blank, or that have no SEO record yet, get "BlogPosting" (the
default the admin form now preselects). A post deliberately set to another type keeps it.
"""
from django.db import migrations


def set_blogposting(apps, schema_editor):
    Blog = apps.get_model("blogs", "Blog")
    ContentType = apps.get_model("contenttypes", "ContentType")
    SEOMetadata = apps.get_model("seo", "SEOMetadata")

    ct, _ = ContentType.objects.get_or_create(app_label="blogs", model="blog")
    seo_rows = SEOMetadata.objects.filter(content_type=ct)
    seo_rows.filter(schema_type="").update(schema_type="BlogPosting")

    has_seo = set(seo_rows.values_list("object_id", flat=True))
    SEOMetadata.objects.bulk_create([
        SEOMetadata(content_type=ct, object_id=pk, schema_type="BlogPosting")
        for pk in Blog._base_manager.exclude(pk__in=has_seo).values_list("pk", flat=True)
    ])


class Migration(migrations.Migration):
    dependencies = [
        ("blogs", "0003_blog_reactions"),
        ("seo", "0001_initial"),
        ("contenttypes", "0002_remove_content_type_name"),
    ]

    operations = [migrations.RunPython(set_blogposting, migrations.RunPython.noop)]
