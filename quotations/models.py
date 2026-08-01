from datetime import timedelta
from decimal import Decimal
import re

from django.conf import settings
from django.core.exceptions import ValidationError
from django.db import models
from django.db.models import Max, Sum
from django.utils import timezone


DEFAULT_TERMS = """80% down payment required upon confirmation unless agreed separately.
Any additional work outside the agreed scope will be charged separately.
Balance payable within 3 weeks from confirmation.
1-year warranty on the system, excluding misuse.
Quotation validity: 30 days."""


class QuotationSettings(models.Model):
    company_name = models.CharField(
        max_length=180,
        default="WORLD LINK SECURITY SYSTEMS",
    )
    tagline = models.CharField(
        max_length=300,
        default=(
            "Dealing with: Supply, Installation, Services, Maintenance, "
            "Software and Network Solution, Structured Cabling and system design"
        ),
        blank=True,
    )
    logo = models.ImageField(
        upload_to="quotations/settings/",
        blank=True,
        null=True,
    )
    tin = models.CharField(
        max_length=80,
        default="117-922-838",
        blank=True,
    )
    po_box = models.CharField(
        max_length=120,
        default="P.O. BOX 7756",
        blank=True,
    )
    city = models.CharField(
        max_length=100,
        default="MOSHI",
        blank=True,
    )
    primary_phone = models.CharField(
        max_length=40,
        default="0780850748",
        blank=True,
    )
    secondary_phone = models.CharField(
        max_length=40,
        default="0761989473",
        blank=True,
    )
    other_phone = models.CharField(
        max_length=40,
        default="0627605052",
        blank=True,
    )
    email = models.EmailField(
        default="info@worldlinksecurity.co.tz",
        blank=True,
    )
    address = models.CharField(
        max_length=240,
        default="Liwali Street Opp: Umoja Lutheran Hostel",
        blank=True,
    )
    default_currency = models.CharField(
        max_length=10,
        default="TZS",
    )
    default_validity_days = models.PositiveIntegerField(
        default=30,
    )
    default_payment_note = models.CharField(
        max_length=320,
        default=(
            "Remaining payment to be completed within 3 weeks "
            "from quotation start date."
        ),
        blank=True,
    )
    default_terms = models.TextField(
        default=DEFAULT_TERMS,
        blank=True,
        help_text="Enter one term per line.",
    )
    approval_statement = models.CharField(
        max_length=320,
        default=(
            "I have read the terms and conditions attached "
            "and approve this quotation."
        ),
        blank=True,
    )
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        verbose_name = "Quotation defaults"
        verbose_name_plural = "Quotation defaults"

    def save(self, *args, **kwargs):
        self.pk = 1
        super().save(*args, **kwargs)

    @classmethod
    def load(cls):
        obj, _ = cls.objects.get_or_create(pk=1)
        return obj

    def __str__(self):
        return "WorldLink quotation defaults"


class Quotation(models.Model):
    DOCUMENT_QUOTATION = "quotation"
    DOCUMENT_PROFORMA = "proforma"
    DOCUMENT_INVOICE = "invoice"

    DOCUMENT_TYPE_CHOICES = [
        (DOCUMENT_QUOTATION, "Quotation"),
        (DOCUMENT_PROFORMA, "Proforma invoice"),
        (DOCUMENT_INVOICE, "Invoice"),
    ]

    LAYOUT_EQUIPMENT = "equipment"
    LAYOUT_SERVICE = "service"
    LAYOUT_MIXED = "mixed"

    LAYOUT_TYPE_CHOICES = [
        (LAYOUT_EQUIPMENT, "Equipment / installation"),
        (LAYOUT_SERVICE, "Software / professional service"),
        (LAYOUT_MIXED, "Mixed equipment and services"),
    ]

    STATUS_DRAFT = "draft"
    STATUS_SENT = "sent"
    STATUS_ACCEPTED = "accepted"
    STATUS_REJECTED = "rejected"
    STATUS_EXPIRED = "expired"
    STATUS_CANCELLED = "cancelled"

    STATUS_CHOICES = [
        (STATUS_DRAFT, "Draft"),
        (STATUS_SENT, "Sent"),
        (STATUS_ACCEPTED, "Accepted"),
        (STATUS_REJECTED, "Rejected"),
        (STATUS_EXPIRED, "Expired"),
        (STATUS_CANCELLED, "Cancelled"),
    ]

    inquiry = models.ForeignKey(
        "enquiries.Inquiry",
        on_delete=models.SET_NULL,
        null=True,
        blank=True,
        related_name="quotations",
    )
    number = models.CharField(
        max_length=40,
        unique=True,
        blank=True,
        db_index=True,
    )
    document_type = models.CharField(
        max_length=20,
        choices=DOCUMENT_TYPE_CHOICES,
        default=DOCUMENT_QUOTATION,
    )
    layout_type = models.CharField(
        max_length=20,
        choices=LAYOUT_TYPE_CHOICES,
        default=LAYOUT_EQUIPMENT,
    )
    status = models.CharField(
        max_length=20,
        choices=STATUS_CHOICES,
        default=STATUS_DRAFT,
        db_index=True,
    )
    issue_date = models.DateField(default=timezone.localdate)
    valid_until = models.DateField(null=True, blank=True)
    currency = models.CharField(max_length=10, default="TZS")

    customer_name = models.CharField(max_length=160)
    customer_company = models.CharField(max_length=180, blank=True)
    customer_phone = models.CharField(max_length=40, blank=True)
    customer_email = models.EmailField(blank=True)
    customer_address = models.CharField(max_length=240, blank=True)
    project_title = models.CharField(max_length=300)

    company_name = models.CharField(max_length=180, blank=True)
    company_tagline = models.CharField(max_length=300, blank=True)
    company_logo = models.ImageField(
        upload_to="quotations/logos/",
        blank=True,
        null=True,
    )
    company_tin = models.CharField(max_length=80, blank=True)
    company_po_box = models.CharField(max_length=120, blank=True)
    company_city = models.CharField(max_length=100, blank=True)
    company_primary_phone = models.CharField(max_length=40, blank=True)
    company_secondary_phone = models.CharField(max_length=40, blank=True)
    company_other_phone = models.CharField(max_length=40, blank=True)
    company_email = models.EmailField(blank=True)
    company_address = models.CharField(max_length=240, blank=True)

    payment_received = models.DecimalField(
        max_digits=16,
        decimal_places=2,
        default=Decimal("0.00"),
    )
    payment_note = models.CharField(max_length=320, blank=True)
    internal_note = models.TextField(blank=True)
    terms = models.TextField(
        blank=True,
        help_text="Enter one term per line.",
    )
    approval_statement = models.CharField(max_length=320, blank=True)

    created_by = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.SET_NULL,
        null=True,
        blank=True,
        related_name="created_worldlink_quotations",
    )
    updated_by = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.SET_NULL,
        null=True,
        blank=True,
        related_name="updated_worldlink_quotations",
    )
    sent_at = models.DateTimeField(null=True, blank=True, editable=False)
    accepted_at = models.DateTimeField(null=True, blank=True, editable=False)
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        ordering = ["-issue_date", "-id"]
        indexes = [
            models.Index(
                fields=["status", "issue_date"],
                name="quote_status_issue_idx",
            ),
            models.Index(
                fields=["customer_name", "issue_date"],
                name="quote_customer_issue_idx",
            ),
        ]

    def clean(self):
        super().clean()

        if self.valid_until and self.valid_until < self.issue_date:
            raise ValidationError(
                {"valid_until": "The validity date cannot be before the issue date."}
            )

        if self.payment_received < 0:
            raise ValidationError(
                {"payment_received": "Payment received cannot be negative."}
            )

    def _next_number(self):
        year = self.issue_date.year
        prefix = {
            self.DOCUMENT_QUOTATION: "WL-Q",
            self.DOCUMENT_PROFORMA: "WL-PF",
            self.DOCUMENT_INVOICE: "WL-INV",
        }.get(self.document_type, "WL-Q")
        full_prefix = f"{prefix}-{year}-"

        highest = (
            Quotation.objects.filter(number__startswith=full_prefix)
            .aggregate(max_number=Max("number"))
            .get("max_number")
        )

        next_sequence = 1
        if highest:
            try:
                next_sequence = int(highest.rsplit("-", 1)[-1]) + 1
            except (TypeError, ValueError):
                next_sequence = 1

        return f"{full_prefix}{next_sequence:04d}"

    def apply_company_defaults(self):
        defaults = QuotationSettings.load()

        field_mapping = {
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
            "currency": defaults.default_currency,
            "payment_note": defaults.default_payment_note,
            "terms": defaults.default_terms,
            "approval_statement": defaults.approval_statement,
        }

        for field_name, value in field_mapping.items():
            if not getattr(self, field_name):
                setattr(self, field_name, value)

        if not self.valid_until and self.issue_date:
            self.valid_until = self.issue_date + timedelta(
                days=defaults.default_validity_days
            )

    def save(self, *args, **kwargs):
        if self._state.adding:
            self.apply_company_defaults()

        if not self.number:
            self.number = self._next_number()

        if self.status == self.STATUS_SENT and not self.sent_at:
            self.sent_at = timezone.now()

        if self.status == self.STATUS_ACCEPTED and not self.accepted_at:
            self.accepted_at = timezone.now()

        super().save(*args, **kwargs)

    @property
    def subtotal(self):
        annotated_total = self.items.aggregate(
            total=Sum("amount")
        ).get("total")
        return annotated_total or Decimal("0.00")

    @property
    def total(self):
        return self.subtotal

    @property
    def balance_due(self):
        balance = self.total - self.payment_received
        return max(balance, Decimal("0.00"))

    @property
    def is_expired(self):
        return bool(
            self.valid_until
            and self.valid_until < timezone.localdate()
            and self.status in {self.STATUS_DRAFT, self.STATUS_SENT}
        )

    @property
    def customer_display_name(self):
        return self.customer_company or self.customer_name

    @property
    def document_title(self):
        return self.get_document_type_display().upper()

    @property
    def logo_path(self):
        if self.company_logo:
            try:
                return self.company_logo.path
            except (NotImplementedError, ValueError):
                return None

        defaults = QuotationSettings.load()
        if defaults.logo:
            try:
                return defaults.logo.path
            except (NotImplementedError, ValueError):
                return None

        return None

    @property
    def terms_list(self):
        """
        Return one clean term per line.

        Staff may type terms either without numbering::

            80% down payment upon confirmation

        or with numbering::

            1. 80% down payment upon confirmation

        Only an actual list prefix such as ``1. `` or ``1) `` is removed.
        Percentages and other values beginning with numbers are preserved.
        """
        terms = []
        numbered_prefix = re.compile(r"^\s*\d+\s*[.)\-:]\s+")

        for raw_line in (self.terms or "").splitlines():
            line = raw_line.strip()
            if not line:
                continue

            line = numbered_prefix.sub("", line, count=1).strip()
            if line:
                terms.append(line)

        return terms

    def __str__(self):
        return f"{self.number} - {self.customer_display_name}"


class QuotationItem(models.Model):
    LINE_ITEM = "item"
    LINE_SERVICE = "service"

    LINE_TYPE_CHOICES = [
        (LINE_ITEM, "Equipment / item"),
        (LINE_SERVICE, "Service / module"),
    ]

    quotation = models.ForeignKey(
        Quotation,
        on_delete=models.CASCADE,
        related_name="items",
    )
    position = models.PositiveIntegerField(default=1)
    line_type = models.CharField(
        max_length=20,
        choices=LINE_TYPE_CHOICES,
        default=LINE_ITEM,
    )
    title = models.CharField(max_length=220)
    description = models.TextField(blank=True)
    quantity = models.DecimalField(
        max_digits=12,
        decimal_places=2,
        default=Decimal("1.00"),
    )
    unit_price = models.DecimalField(
        max_digits=16,
        decimal_places=2,
        default=Decimal("0.00"),
    )
    amount = models.DecimalField(
        max_digits=16,
        decimal_places=2,
        default=Decimal("0.00"),
    )

    class Meta:
        ordering = ["position", "id"]

    def clean(self):
        super().clean()

        if self.quantity <= 0:
            raise ValidationError({"quantity": "Quantity must be greater than zero."})

        if self.unit_price < 0 or self.amount < 0:
            raise ValidationError("Prices cannot be negative.")

    def save(self, *args, **kwargs):
        if self.line_type == self.LINE_SERVICE:
            self.quantity = Decimal("1.00")
            if self.amount <= 0 and self.unit_price > 0:
                self.amount = self.unit_price
            self.unit_price = self.amount
        else:
            self.amount = self.quantity * self.unit_price

        super().save(*args, **kwargs)

    @property
    def line_total(self):
        return self.amount

    def __str__(self):
        return f"{self.quotation.number} - {self.title}"


class QuotationActivity(models.Model):
    TYPE_CREATED = "created"
    TYPE_UPDATED = "updated"
    TYPE_STATUS = "status"
    TYPE_NOTE = "note"
    TYPE_PDF = "pdf"

    TYPE_CHOICES = [
        (TYPE_CREATED, "Created"),
        (TYPE_UPDATED, "Updated"),
        (TYPE_STATUS, "Status change"),
        (TYPE_NOTE, "Internal note"),
        (TYPE_PDF, "PDF generated"),
    ]

    quotation = models.ForeignKey(
        Quotation,
        on_delete=models.CASCADE,
        related_name="activities",
    )
    actor = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.SET_NULL,
        null=True,
        blank=True,
        related_name="worldlink_quotation_activities",
    )
    activity_type = models.CharField(
        max_length=20,
        choices=TYPE_CHOICES,
        default=TYPE_UPDATED,
    )
    title = models.CharField(max_length=180)
    detail = models.TextField(blank=True)
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        ordering = ["-created_at", "-id"]

    @property
    def actor_name(self):
        if not self.actor:
            return "WorldLink system"
        return (
            self.actor.get_full_name().strip()
            or self.actor.email
            or self.actor.username
        )

    def __str__(self):
        return f"{self.quotation.number} - {self.title}"
