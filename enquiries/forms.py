import re

from django import forms

from .models import Inquiry


class InquiryForm(forms.ModelForm):
    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        from core.website_language import localize_form
        localize_form(self)

    class Meta:
        model = Inquiry

        fields = [
            "name",
            "company",
            "phone",
            "email",
            "service",
            "location",
            "message",
        ]

        labels = {
            "name": "Full name",
            "company": "Company or organisation",
            "phone": "Phone number",
            "email": "Email address",
            "service": "Service required",
            "location": "Project location",
            "message": "Project details",
        }

        widgets = {
            "name": forms.TextInput(
                attrs={
                    "placeholder": "Your full name",
                    "autocomplete": "name",
                }
            ),
            "company": forms.TextInput(
                attrs={
                    "placeholder": "Company or organisation (optional)",
                    "autocomplete": "organization",
                }
            ),
            "phone": forms.TextInput(
                attrs={
                    "placeholder": "Example: 0780 850 748",
                    "autocomplete": "tel",
                    "inputmode": "tel",
                }
            ),
            "email": forms.EmailInput(
                attrs={
                    "placeholder": "Email address (optional)",
                    "autocomplete": "email",
                }
            ),
            "service": forms.Select(),
            "location": forms.TextInput(
                attrs={
                    "placeholder": "Project location",
                    "autocomplete": "address-level2",
                }
            ),
            "message": forms.Textarea(
                attrs={
                    "placeholder": (
                        "Describe the service, site size, "
                        "main requirement and expected outcome"
                    ),
                    "rows": 6,
                    "maxlength": 3000,
                }
            ),
        }

    def clean_name(self):
        name = " ".join(
            self.cleaned_data["name"].split()
        )

        if len(name) < 2:
            raise forms.ValidationError(
                "Enter your full name."
            )

        return name

    def clean_company(self):
        return " ".join(
            self.cleaned_data.get(
                "company",
                "",
            ).split()
        )

    def clean_location(self):
        return " ".join(
            self.cleaned_data.get(
                "location",
                "",
            ).split()
        )

    def clean_phone(self):
        original_phone = self.cleaned_data["phone"].strip()

        digits = re.sub(
            r"\D",
            "",
            original_phone,
        )

        if digits.startswith("255") and len(digits) == 12:
            return f"+{digits}"

        if digits.startswith("0") and len(digits) == 10:
            return f"+255{digits[1:]}"

        if digits.startswith("7") and len(digits) == 9:
            return f"+255{digits}"

        if 8 <= len(digits) <= 15:
            return f"+{digits}"

        raise forms.ValidationError(
            "Enter a valid phone number, such as 0780 850 748."
        )

    def clean_message(self):
        message = self.cleaned_data["message"].strip()

        if len(message) > 3000:
            raise forms.ValidationError("Please keep your request within 3,000 characters.")

        if len(message) < 10:
            raise forms.ValidationError(
                "Provide a little more information about your request."
            )

        return message