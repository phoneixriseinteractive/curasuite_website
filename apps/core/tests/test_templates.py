"""CuraSuite — template hygiene checks."""
import re
from pathlib import Path

from django.conf import settings
from django.test import SimpleTestCase

# Django's {# #} comments are single-line only: one spanning lines is printed on the page.
MULTILINE_COMMENT = re.compile(r"\{#(?:(?!#\}).)*?\n", re.S)


class TemplateCommentTest(SimpleTestCase):
    def test_no_multiline_hash_comments(self):
        offenders = []
        for path in sorted(Path(settings.BASE_DIR, "templates").rglob("*.html")):
            text = path.read_text(encoding="utf-8")
            for m in MULTILINE_COMMENT.finditer(text):
                line = text.count("\n", 0, m.start()) + 1
                offenders.append(f"{path.relative_to(settings.BASE_DIR)}:{line}")
        self.assertEqual(offenders, [], "Use {% comment %}…{% endcomment %} for multi-line comments")
