"""CuraSuite — Lead popup public endpoint (HTMX)."""
from django.shortcuts import render
from django.views.decorators.http import require_POST

from apps.integrations.services import verify_captcha

from .forms import PopupLeadForm
from .selectors import get_popup_settings
from .services import submit_popup

CAPTCHA_ERROR = "We couldn't verify you're human. Please try again."


@require_POST
def submit(request):
    form = PopupLeadForm(request.POST)
    if form.is_valid() and not verify_captcha(request):
        form.add_error(None, CAPTCHA_ERROR)
    if form.is_valid():
        d = form.cleaned_data
        submission = submit_popup(
            organisation=d["organisation"], locations=d["locations"],
            full_name=d["full_name"], email=d["email"], phone=d["phone"],
            page_url=d.get("page_url", ""),
        )
        return render(request, "popups/partials/success.html", {
            "submission": submission, "choice": d["organisation"],
        })
    # 200 (not 422) so htmx swaps the re-rendered fields with their error messages in.
    return render(request, "popups/partials/form_errors.html", {"form": form, "popup": get_popup_settings()})
