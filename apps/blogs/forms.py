"""CuraSuite — Blogs Forms"""
from django import forms


class BlogCommentForm(forms.Form):
    """Public comment form on a blog post. Comments are held for moderation."""

    author_name  = forms.CharField(max_length=100, label="Name")
    author_email = forms.EmailField(label="Email", help_text="Never published.")
    content      = forms.CharField(max_length=2000, min_length=3, label="Comment", widget=forms.Textarea)
    # Honeypot: hidden from people, often filled in by bots.
    website      = forms.CharField(required=False)

    def clean_author_name(self):
        return self.cleaned_data["author_name"].strip()

    def clean_content(self):
        return self.cleaned_data["content"].strip()

    @property
    def is_spam(self) -> bool:
        return bool(self.cleaned_data.get("website"))
