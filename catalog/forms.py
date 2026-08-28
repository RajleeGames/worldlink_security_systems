from django import forms

from .models import CatalogEnquiry


class CatalogEnquiryForm(forms.ModelForm):
    class Meta:
        model = CatalogEnquiry
        fields = ("name", "phone", "email", "company", "quantity", "message")
        widgets = {
            "name": forms.TextInput(attrs={"placeholder": "Your name"}),
            "phone": forms.TextInput(attrs={"placeholder": "Phone / WhatsApp"}),
            "email": forms.EmailInput(attrs={"placeholder": "Email (optional)"}),
            "company": forms.TextInput(attrs={"placeholder": "Company / organisation (optional)"}),
            "quantity": forms.NumberInput(attrs={"min": 1}),
            "message": forms.Textarea(
                attrs={
                    "rows": 4,
                    "placeholder": "Tell us what you need, location, quantity or installation requirement.",
                }
            ),
        }
