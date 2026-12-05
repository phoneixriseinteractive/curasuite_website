"""CuraSuite — Lead popup public form."""
from django import forms

from .models import PopupChoice
from .selectors import get_active_choice


class PopupLeadForm(forms.Form):
    organisation = forms.UUIDField()
    locations = forms.UUIDField()
    full_name = forms.CharField(max_length=200, label="Full name")
    email = forms.EmailField(label="Email")
    phone = forms.CharField(max_length=20, label="Phone number")
    page_url = forms.CharField(max_length=500, required=False)

    def clean_full_name(self):
        name = self.cleaned_data["full_name"].strip()
        if len(name) < 2:
            raise forms.ValidationError("Please enter your name.")
        return name

    def clean_email(self):
        return self.cleaned_data["email"].lower().strip()

    def clean_phone(self):
        phone = self.cleaned_data["phone"].strip()
        digits = "".join(c for c in phone if c.isdigit())
        if not 10 <= len(digits) <= 15:
            raise forms.ValidationError("Please enter a valid phone number.")
        return phone

    def clean_organisation(self):
        choice = get_active_choice(self.cleaned_data["organisation"], PopupChoice.Step.ORGANISATION)
        if not choice:
            raise forms.ValidationError("Please choose your organisation type.")
        return choice

    def clean_locations(self):
        choice = get_active_choice(self.cleaned_data["locations"], PopupChoice.Step.LOCATIONS)
        if not choice:
            raise forms.ValidationError("Please choose the number of locations.")
        return choice
