from datetime import timedelta
from decimal import Decimal, InvalidOperation

from django import forms
from django.forms import BaseInlineFormSet, inlineformset_factory
from django.utils import timezone

from .models import (
    Quotation,
    QuotationItem,
    QuotationSettings,
)


INPUT_CLASS = "quotation-input"
SELECT_CLASS = "quotation-select"
TEXTAREA_CLASS = "quotation-textarea"


class CleanNumberInput(forms.NumberInput):
    """Render whole Decimal values without unnecessary trailing zeros."""

    def format_value(self, value):
        if value in (None, ""):
            return ""

        try:
            number = Decimal(str(value))
        except (InvalidOperation, TypeError, ValueError):
            return super().format_value(value)

        if number == number.to_integral_value():
            return str(int(number))

        return format(number.normalize(), "f")


class QuotationForm(forms.ModelForm):
    class Meta:
        model = Quotation
        fields = [
            "document_type",
            "layout_type",
            "issue_date",
            "valid_until",
            "currency",
            "customer_name",
            "customer_company",
            "customer_phone",
            "customer_email",
            "customer_address",
            "project_title",
            "company_name",
            "company_tagline",
            "company_logo",
            "company_tin",
            "company_po_box",
            "company_city",
            "company_primary_phone",
            "company_secondary_phone",
            "company_other_phone",
            "company_email",
            "company_address",
            "payment_received",
            "payment_note",
            "terms",
            "approval_statement",
            "internal_note",
        ]
        widgets = {
            "document_type": forms.Select(attrs={"class": SELECT_CLASS}),
            "layout_type": forms.Select(
                attrs={
                    "class": SELECT_CLASS,
                    "data-quotation-layout": "true",
                }
            ),
            "issue_date": forms.DateInput(
                attrs={"class": INPUT_CLASS, "type": "date"}
            ),
            "valid_until": forms.DateInput(
                attrs={"class": INPUT_CLASS, "type": "date"}
            ),
            "currency": forms.TextInput(
                attrs={"class": INPUT_CLASS, "placeholder": "TZS"}
            ),
            "customer_name": forms.TextInput(
                attrs={"class": INPUT_CLASS, "placeholder": "Customer contact name"}
            ),
            "customer_company": forms.TextInput(
                attrs={"class": INPUT_CLASS, "placeholder": "Business or organisation"}
            ),
            "customer_phone": forms.TextInput(
                attrs={"class": INPUT_CLASS, "placeholder": "Customer phone"}
            ),
            "customer_email": forms.EmailInput(
                attrs={"class": INPUT_CLASS, "placeholder": "Customer email"}
            ),
            "customer_address": forms.TextInput(
                attrs={"class": INPUT_CLASS, "placeholder": "Customer address or location"}
            ),
            "project_title": forms.Textarea(
                attrs={
                    "class": TEXTAREA_CLASS,
                    "rows": 2,
                    "placeholder": "Example: Development and installation of supermarket POS",
                }
            ),
            "company_name": forms.TextInput(attrs={"class": INPUT_CLASS}),
            "company_tagline": forms.Textarea(
                attrs={"class": TEXTAREA_CLASS, "rows": 2}
            ),
            "company_logo": forms.ClearableFileInput(
                attrs={"class": "quotation-file-input", "accept": "image/*"}
            ),
            "company_tin": forms.TextInput(attrs={"class": INPUT_CLASS}),
            "company_po_box": forms.TextInput(attrs={"class": INPUT_CLASS}),
            "company_city": forms.TextInput(attrs={"class": INPUT_CLASS}),
            "company_primary_phone": forms.TextInput(attrs={"class": INPUT_CLASS}),
            "company_secondary_phone": forms.TextInput(attrs={"class": INPUT_CLASS}),
            "company_other_phone": forms.TextInput(attrs={"class": INPUT_CLASS}),
            "company_email": forms.EmailInput(attrs={"class": INPUT_CLASS}),
            "company_address": forms.TextInput(attrs={"class": INPUT_CLASS}),
            "payment_received": CleanNumberInput(
                attrs={
                    "class": INPUT_CLASS,
                    "min": "0",
                    "step": "1",
                    "inputmode": "numeric",
                    "data-clean-number": "true",
                }
            ),
            "payment_note": forms.Textarea(
                attrs={"class": TEXTAREA_CLASS, "rows": 2}
            ),
            "terms": forms.Textarea(
                attrs={
                    "class": TEXTAREA_CLASS,
                    "rows": 7,
                    "placeholder": "Enter one term per line.",
                }
            ),
            "approval_statement": forms.Textarea(
                attrs={"class": TEXTAREA_CLASS, "rows": 2}
            ),
            "internal_note": forms.Textarea(
                attrs={
                    "class": TEXTAREA_CLASS,
                    "rows": 3,
                    "placeholder": "Visible only to WorldLink staff.",
                }
            ),
        }
        labels = {
            "document_type": "Document title",
            "layout_type": "Table format",
            "issue_date": "Issue date",
            "valid_until": "Valid until",
            "currency": "Currency",
            "customer_name": "Customer name",
            "customer_company": "Customer company",
            "customer_phone": "Customer phone",
            "customer_email": "Customer email",
            "customer_address": "Customer address / project location",
            "project_title": "Project title",
            "company_tagline": "Company service line",
            "company_tin": "TIN",
            "company_po_box": "P.O. Box",
            "company_city": "City",
            "company_primary_phone": "Primary phone",
            "company_secondary_phone": "Secondary phone",
            "company_other_phone": "Other phone",
            "company_email": "Company email",
            "company_address": "Company address",
            "payment_received": "Payment received",
            "payment_note": "Balance note",
            "approval_statement": "Client approval statement",
            "internal_note": "Internal note",
        }

    def __init__(self, *args, inquiry=None, **kwargs):
        super().__init__(*args, **kwargs)

        if self.instance and self.instance.pk:
            return

        defaults = QuotationSettings.load()
        issue_date = timezone.localdate()

        default_initial = {
            "document_type": Quotation.DOCUMENT_QUOTATION,
            "layout_type": Quotation.LAYOUT_EQUIPMENT,
            "issue_date": issue_date,
            "valid_until": issue_date + timedelta(days=defaults.default_validity_days),
            "currency": defaults.default_currency,
            "company_name": defaults.company_name,
            "company_tagline": defaults.tagline,
            "company_tin": defaults.tin,
            "company_po_box": defaults.po_box,
            "company_city": defaults.city,
            "company_primary_phone": defaults.primary_phone,
            "company_secondary_phone": defaults.secondary_phone,
            "company_other_phone": defaults.other_phone,
            "company_email": defaults.email,
            "company_address": defaults.address,
            "payment_received": Decimal("0.00"),
            "payment_note": defaults.default_payment_note,
            "terms": defaults.default_terms,
            "approval_statement": defaults.approval_statement,
        }

        if inquiry:
            default_initial.update(
                {
                    "customer_name": inquiry.name,
                    "customer_company": inquiry.company,
                    "customer_phone": inquiry.phone,
                    "customer_email": inquiry.email,
                    "customer_address": inquiry.location,
                    "project_title": inquiry.get_service_display(),
                    "layout_type": (
                        Quotation.LAYOUT_SERVICE
                        if inquiry.service == "software"
                        else Quotation.LAYOUT_EQUIPMENT
                    ),
                }
            )

        for field_name, value in default_initial.items():
            if field_name not in self.initial:
                self.initial[field_name] = value

    def clean_currency(self):
        return self.cleaned_data["currency"].strip().upper()


class QuotationItemForm(forms.ModelForm):
    class Meta:
        model = QuotationItem
        fields = [
            "position",
            "line_type",
            "title",
            "description",
            "quantity",
            "unit_price",
            "amount",
        ]
        widgets = {
            "position": forms.HiddenInput(),
            "line_type": forms.Select(
                attrs={"class": SELECT_CLASS, "data-line-type": "true"}
            ),
            "title": forms.TextInput(
                attrs={
                    "class": INPUT_CLASS,
                    "placeholder": "Item, service or module name",
                }
            ),
            "description": forms.Textarea(
                attrs={
                    "class": TEXTAREA_CLASS,
                    "rows": 3,
                    "placeholder": "Scope, specifications or deliverables",
                }
            ),
            "quantity": CleanNumberInput(
                attrs={
                    "class": INPUT_CLASS,
                    "min": "1",
                    "step": "1",
                    "inputmode": "numeric",
                    "data-quantity": "true",
                    "data-clean-number": "true",
                }
            ),
            "unit_price": CleanNumberInput(
                attrs={
                    "class": INPUT_CLASS,
                    "min": "0",
                    "step": "1",
                    "inputmode": "numeric",
                    "data-unit-price": "true",
                    "data-clean-number": "true",
                }
            ),
            "amount": CleanNumberInput(
                attrs={
                    "class": INPUT_CLASS,
                    "min": "0",
                    "step": "1",
                    "inputmode": "numeric",
                    "data-direct-amount": "true",
                    "data-clean-number": "true",
                }
            ),
        }
        labels = {
            "line_type": "Line type",
            "title": "Item / service name",
            "description": "Description / scope",
            "quantity": "Quantity",
            "unit_price": "Unit price",
            "amount": "Amount",
        }

    def __init__(self, *args, layout_type=None, **kwargs):
        self.layout_type = layout_type or Quotation.LAYOUT_EQUIPMENT
        super().__init__(*args, **kwargs)

        if self.layout_type == Quotation.LAYOUT_EQUIPMENT:
            self.fields["line_type"].initial = QuotationItem.LINE_ITEM
        elif self.layout_type == Quotation.LAYOUT_SERVICE:
            self.fields["line_type"].initial = QuotationItem.LINE_SERVICE

    def clean(self):
        cleaned_data = super().clean()

        if cleaned_data.get("DELETE"):
            return cleaned_data

        line_type = cleaned_data.get("line_type")
        quantity = cleaned_data.get("quantity") or Decimal("0.00")
        unit_price = cleaned_data.get("unit_price") or Decimal("0.00")
        amount = cleaned_data.get("amount") or Decimal("0.00")

        if self.layout_type == Quotation.LAYOUT_EQUIPMENT:
            line_type = QuotationItem.LINE_ITEM
        elif self.layout_type == Quotation.LAYOUT_SERVICE:
            line_type = QuotationItem.LINE_SERVICE

        cleaned_data["line_type"] = line_type

        if line_type == QuotationItem.LINE_SERVICE:
            if amount <= 0:
                self.add_error("amount", "Enter the service amount.")
            cleaned_data["quantity"] = Decimal("1.00")
            cleaned_data["unit_price"] = amount
        else:
            if quantity <= 0:
                self.add_error("quantity", "Enter a quantity greater than zero.")
            if unit_price < 0:
                self.add_error("unit_price", "Unit price cannot be negative.")
            cleaned_data["amount"] = quantity * unit_price

        return cleaned_data

    def save(self, commit=True):
        instance = super().save(commit=False)
        instance.line_type = self.cleaned_data["line_type"]
        instance.quantity = self.cleaned_data["quantity"]
        instance.unit_price = self.cleaned_data["unit_price"]
        instance.amount = self.cleaned_data["amount"]

        if commit:
            instance.save()

        return instance


class BaseQuotationItemFormSet(BaseInlineFormSet):
    def clean(self):
        super().clean()

        if any(self.errors):
            return

        active_forms = [
            form
            for form in self.forms
            if form.cleaned_data
            and not form.cleaned_data.get("DELETE")
            and form.cleaned_data.get("title")
        ]

        if not active_forms:
            raise forms.ValidationError(
                "Add at least one quotation item or service."
            )

        for index, form in enumerate(active_forms, start=1):
            form.instance.position = index


QuotationItemFormSet = inlineformset_factory(
    Quotation,
    QuotationItem,
    form=QuotationItemForm,
    formset=BaseQuotationItemFormSet,
    extra=1,
    can_delete=True,
    min_num=1,
    validate_min=True,
)


class QuotationSettingsForm(forms.ModelForm):
    class Meta:
        model = QuotationSettings
        fields = [
            "company_name",
            "tagline",
            "logo",
            "tin",
            "po_box",
            "city",
            "primary_phone",
            "secondary_phone",
            "other_phone",
            "email",
            "address",
            "default_currency",
            "default_validity_days",
            "default_payment_note",
            "default_terms",
            "approval_statement",
        ]
        widgets = {
            "company_name": forms.TextInput(attrs={"class": INPUT_CLASS}),
            "tagline": forms.Textarea(attrs={"class": TEXTAREA_CLASS, "rows": 2}),
            "logo": forms.ClearableFileInput(
                attrs={"class": "quotation-file-input", "accept": "image/*"}
            ),
            "tin": forms.TextInput(attrs={"class": INPUT_CLASS}),
            "po_box": forms.TextInput(attrs={"class": INPUT_CLASS}),
            "city": forms.TextInput(attrs={"class": INPUT_CLASS}),
            "primary_phone": forms.TextInput(attrs={"class": INPUT_CLASS}),
            "secondary_phone": forms.TextInput(attrs={"class": INPUT_CLASS}),
            "other_phone": forms.TextInput(attrs={"class": INPUT_CLASS}),
            "email": forms.EmailInput(attrs={"class": INPUT_CLASS}),
            "address": forms.TextInput(attrs={"class": INPUT_CLASS}),
            "default_currency": forms.TextInput(attrs={"class": INPUT_CLASS}),
            "default_validity_days": forms.NumberInput(
                attrs={"class": INPUT_CLASS, "min": "1"}
            ),
            "default_payment_note": forms.Textarea(
                attrs={"class": TEXTAREA_CLASS, "rows": 2}
            ),
            "default_terms": forms.Textarea(
                attrs={"class": TEXTAREA_CLASS, "rows": 7}
            ),
            "approval_statement": forms.Textarea(
                attrs={"class": TEXTAREA_CLASS, "rows": 2}
            ),
        }


class QuotationNoteForm(forms.Form):
    note = forms.CharField(
        label="Internal note",
        max_length=2000,
        widget=forms.Textarea(
            attrs={
                "class": TEXTAREA_CLASS,
                "rows": 3,
                "placeholder": "Add an internal note about this quotation.",
            }
        ),
    )
