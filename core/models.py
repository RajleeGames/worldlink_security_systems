from django.core.validators import (
    MaxValueValidator,
    MinValueValidator,
)
import uuid
from django.core.exceptions import ValidationError
from django.utils import timezone
from django.db import models
from .review_links import validate_review_url


class SiteSettings(models.Model):
    street_address = models.CharField(max_length=220, blank=True, help_text="Exact street/building for structured data, if publicly available. Do not invent an address.")

    google_review_url = models.URLField(max_length=1000, blank=True, validators=[validate_review_url], help_text="Paste the Google Business Profile review link. Leave empty to hide review features.")

    company_name = models.CharField(
        max_length=120,
        default="WorldLink Security Systems",
    )

    tagline = models.CharField(
        max_length=180,
        default="Linking security to every corner",
    )

    short_description = models.TextField(
        default=(
            "Integrated security, networking and software solutions "
            "for homes, businesses and institutions."
        )
    )

    primary_phone = models.CharField(
        max_length=30,
        default="0780 850 748",
    )

    secondary_phone = models.CharField(
        max_length=30,
        default="0754 209 615",
        blank=True,
    )

    whatsapp_number = models.CharField(
        max_length=30,
        default="255780850748",
        blank=True,
    )

    email = models.EmailField(
        default="info@worldlinksecurity.co.tz",
    )

    address = models.CharField(
        max_length=220,
        default="Moshi, Kilimanjaro, Tanzania",
    )

    working_hours = models.CharField(
        max_length=120,
        default="Monday–Saturday, 08:00–18:00",
    )

    google_maps_embed_url = models.URLField(
        max_length=2000,
        blank=True,
        help_text=(
            "Paste only the Google Maps iframe src URL. "
            "It should normally begin with "
            "https://www.google.com/maps/embed"
        ),
    )

    google_maps_url = models.URLField(
        max_length=2000,
        blank=True,
        help_text=(
            "Paste the normal public Google Maps location link "
            "used by the Open in Google Maps button."
        ),
    )

    logo = models.ImageField(
        upload_to="branding/",
        blank=True,
        null=True,
    )

    portal_login_image = models.ImageField(
        upload_to="site/portal/",
        blank=True,
        null=True,
        help_text=(
            "Landscape image displayed on the right side "
            "of the staff portal login page."
        ),
    )

    portal_login_image_alt = models.CharField(
        max_length=180,
        blank=True,
        default="WorldLink Security Systems operations",
    )

    favicon = models.ImageField(
        upload_to="branding/",
        blank=True,
        null=True,
    )

    facebook_url = models.URLField(
        max_length=1000,
        blank=True,
    )

    instagram_url = models.URLField(
        max_length=1000,
        blank=True,
    )

    tiktok_url = models.URLField(
        max_length=1000,
        blank=True,
    )

    linkedin_url = models.URLField(
        max_length=1000,
        blank=True,
    )

    youtube_url = models.URLField(
        max_length=1000,
        blank=True,
    )

    updated_at = models.DateTimeField(
        auto_now=True,
    )

    class Meta:
        verbose_name = "Site settings"
        verbose_name_plural = "Site settings"

    def __str__(self):
        return self.company_name

    def save(self, *args, **kwargs):
        self.pk = 1
        super().save(*args, **kwargs)


class Partner(models.Model):
    class PartnerType(models.TextChoices):
        TECHNOLOGY = "technology", "Technology"
        SOFTWARE = "software", "Software platform"
        INFRASTRUCTURE = "infrastructure", "Infrastructure"
        SUPPLIER = "supplier", "Supplier"
        CLIENT = "client", "Client"

    name = models.CharField(
        max_length=140,
    )

    partner_type = models.CharField(
        max_length=30,
        choices=PartnerType.choices,
        default=PartnerType.TECHNOLOGY,
    )

    logo = models.ImageField(
        upload_to="partners/",
        blank=True,
        null=True,
    )

    logo_alt_text = models.CharField(
        max_length=180,
        blank=True,
    )

    website_url = models.URLField(
        max_length=1000,
        blank=True,
    )

    short_note = models.CharField(
        max_length=180,
        blank=True,
    )

    order = models.PositiveIntegerField(
        default=0,
    )

    is_featured = models.BooleanField(
        default=True,
    )

    is_active = models.BooleanField(
        default=True,
    )

    class Meta:
        ordering = [
            "order",
            "name",
        ]

    def __str__(self):
        return self.name


class Certification(models.Model):
    brand = models.CharField(max_length=30, choices=[('dahua', 'Dahua'), ('hikvision', 'Hikvision'), ('navtelecom', 'Navtelecom'), ('mikrotik', 'MikroTik'), ('cisco', 'Cisco')], blank=True)

    holder = models.CharField(max_length=180, blank=True, help_text="Exact credential holder; publish with permission.")

    credential_number = models.CharField(max_length=100, blank=True, help_text="Optional public reference; no confidential identifiers.")

    issued_on = models.DateField(blank=True, null=True)

    expires_on = models.DateField(blank=True, null=True)

    description = models.TextField(blank=True, help_text="Describe the exact scope of this credential.")

    verification_url = models.URLField(max_length=1000, blank=True, help_text="Public manufacturer verification link, if available.")

    document_image = models.ImageField(upload_to="certifications/documents/", blank=True, help_text="Public certificate image; redact sensitive details before upload.")

    name = models.CharField(
        max_length=160,
    )

    issuer = models.CharField(
        max_length=160,
        blank=True,
        help_text=(
            "Example: Dahua Technology, Hikvision, MikroTik."
        ),
    )

    badge = models.ImageField(
        upload_to="certifications/",
        help_text=(
            "Upload a clean PNG, JPG or WebP certification "
            "or partnership badge."
        ),
    )

    alt_text = models.CharField(
        max_length=180,
        blank=True,
        help_text=(
            "Alternative description for the badge image."
        ),
    )

    order = models.PositiveIntegerField(
        default=0,
    )

    is_active = models.BooleanField(
        default=True,
    )

    created_at = models.DateTimeField(
        auto_now_add=True,
    )

    updated_at = models.DateTimeField(
        auto_now=True,
    )

    class Meta:
        ordering = [
            "order",
            "name",
        ]

        verbose_name = (
            "Certification / Partnership Badge"
        )

        verbose_name_plural = (
            "Certification / Partnership Badges"
        )

    def __str__(self):
        return self.name


class TeamMember(models.Model):
    full_name = models.CharField(
        max_length=140,
    )

    role = models.CharField(
        max_length=140,
    )

    short_bio = models.TextField(
        blank=True,
    )

    photo = models.ImageField(
        upload_to="team/",
        blank=True,
        null=True,
    )

    photo_alt_text = models.CharField(
        max_length=180,
        blank=True,
    )

    email = models.EmailField(
        blank=True,
    )

    phone = models.CharField(
        max_length=40,
        blank=True,
    )

    linkedin_url = models.URLField(
        max_length=1000,
        blank=True,
    )

    order = models.PositiveIntegerField(
        default=0,
    )

    is_featured = models.BooleanField(
        default=True,
    )

    is_active = models.BooleanField(
        default=True,
    )

    class Meta:
        ordering = [
            "order",
            "full_name",
        ]

    def __str__(self):
        return self.full_name


class Testimonial(models.Model):
    client_name = models.CharField(
        max_length=140,
    )

    client_position = models.CharField(
        max_length=140,
        blank=True,
    )

    company_name = models.CharField(
        max_length=160,
        blank=True,
    )

    project_type = models.CharField(
        max_length=140,
        blank=True,
    )

    quote = models.TextField()

    client_photo = models.ImageField(
        upload_to="testimonials/",
        blank=True,
        null=True,
    )

    rating = models.PositiveSmallIntegerField(
        default=5,
        validators=[
            MinValueValidator(1),
            MaxValueValidator(5),
        ],
    )

    order = models.PositiveIntegerField(
        default=0,
    )

    is_featured = models.BooleanField(
        default=True,
    )

    is_active = models.BooleanField(
        default=True,
    )

    created_at = models.DateTimeField(
        auto_now_add=True,
    )

    class Meta:
        ordering = [
            "order",
            "-created_at",
        ]

    def __str__(self):
        return self.client_name


class FAQ(models.Model):
    class Category(models.TextChoices):
        GENERAL = "general", "General"
        SECURITY = "security", "Security systems"
        NETWORKING = "networking", "Networking"
        SOFTWARE = "software", "Software"
        SUPPORT = "support", "Support and maintenance"

    category = models.CharField(
        max_length=30,
        choices=Category.choices,
        default=Category.GENERAL,
    )

    question = models.CharField(
        max_length=240,
    )

    answer = models.TextField()

    order = models.PositiveIntegerField(
        default=0,
    )

    is_featured = models.BooleanField(
        default=True,
    )

    is_active = models.BooleanField(
        default=True,
    )

    class Meta:
        ordering = [
            "order",
            "question",
        ]

        verbose_name = "FAQ"
        verbose_name_plural = "FAQs"

    def __str__(self):
        return self.question


class NewsletterSubscriber(models.Model):
    email = models.EmailField(
        unique=True,
    )

    source = models.CharField(
        max_length=40,
        default="footer",
    )

    is_active = models.BooleanField(
        default=True,
    )

    subscribed_at = models.DateTimeField(
        auto_now_add=True,
    )

    updated_at = models.DateTimeField(
        auto_now=True,
    )

    class Meta:
        ordering = [
            "-subscribed_at",
        ]

    def __str__(self):
        return self.email

class WarrantyRecord(models.Model):
    """A public lookup code is a bearer secret; no customer details are returned."""
    code = models.UUIDField(default=uuid.uuid4, unique=True, editable=False)
    equipment = models.CharField(max_length=180, help_text="Public equipment or service description; do not include customer details.")
    starts_on = models.DateField()
    ends_on = models.DateField()
    revoked = models.BooleanField(default=False)
    internal_reference = models.CharField(max_length=180, blank=True)
    internal_notes = models.TextField(blank=True)
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        ordering = ["-created_at"]
        constraints = [models.CheckConstraint(condition=models.Q(ends_on__gte=models.F("starts_on")), name="wl_warranty_dates_valid")]

    def clean(self):
        super().clean()
        if self.starts_on and self.ends_on and self.ends_on < self.starts_on:
            raise ValidationError({"ends_on": "End date must not precede start date."})

    @property
    def coverage_status(self):
        today = timezone.localdate()
        if self.revoked:
            return "Not active"
        if today < self.starts_on:
            return "Not yet active"
        if today > self.ends_on:
            return "Expired"
        return "Within recorded warranty period"

    def __str__(self):
        return self.equipment


class SeasonalCampaign(models.Model):
    title = models.CharField(max_length=120, default="December & New Year 2027")
    title_sw = models.CharField(max_length=120, blank=True)
    eyebrow = models.CharField(max_length=50, default="Seasonal offers")
    eyebrow_sw = models.CharField(max_length=50, blank=True)
    subtitle = models.CharField(max_length=180, default="Special savings on selected security and networking equipment.")
    subtitle_sw = models.CharField(max_length=180, blank=True)
    button_label = models.CharField(max_length=35, default="View offers")
    button_label_sw = models.CharField(max_length=35, blank=True)
    theme = models.CharField(max_length=12, choices=[("emerald", "Emerald & gold"), ("black", "Black & gold"), ("blue", "Corporate blue")], default="emerald")
    background_image = models.ImageField(upload_to="campaigns/backgrounds/", blank=True, help_text="Optional wide decorative artwork; text stays separate and readable.")
    starts_at = models.DateTimeField()
    ends_at = models.DateTimeField()
    is_active = models.BooleanField(default=False, help_text="Enable only after confirming the offers and campaign dates.")
    show_banner = models.BooleanField(default=True)
    show_home = models.BooleanField(default=True)
    show_countdown = models.BooleanField(default=False)
    allow_dismiss = models.BooleanField(default=True)
    products = models.ManyToManyField("catalog.CatalogProduct", blank=True, related_name="seasonal_campaigns", help_text="Select existing products. Their live catalogue price and availability will be shown; no separate promotional price is applied.")
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        ordering = ("-starts_at", "-pk")
        verbose_name = "Seasonal campaign"
        verbose_name_plural = "Seasonal campaigns"

    def __str__(self):
        return self.title

    def clean(self):
        from django.core.exceptions import ValidationError
        if self.starts_at and self.ends_at and self.ends_at <= self.starts_at:
            raise ValidationError({"ends_at": "End time must be after the start time."})


class CampaignPackage(models.Model):
    campaign = models.ForeignKey("core.SeasonalCampaign", on_delete=models.CASCADE, related_name="packages")
    kind = models.CharField(max_length=12, choices=[("cctv4", "4-camera CCTV"), ("cctv8", "8-camera CCTV"), ("cctv16", "16-camera CCTV"), ("wifi", "Wi-Fi business"), ("access", "Access control"), ("fence", "Electric fence")])
    title = models.CharField(max_length=120)
    description = models.TextField(max_length=700, blank=True, help_text="Describe actual package scope and exclusions; do not promise unconfirmed equipment or discounts.")
    image = models.ImageField(upload_to="campaigns/packages/", blank=True)
    order = models.PositiveIntegerField(default=0)
    is_active = models.BooleanField(default=True)

    class Meta:
        ordering = ("order", "pk")

    def __str__(self):
        return self.title

    @property
    def builder_url(self):
        from django.urls import reverse
        if self.kind in ("cctv4", "cctv8", "cctv16"):
            return reverse("catalog:package_detail", kwargs={"kind": "cctv"}) + "?camera_count=" + self.kind[4:]
        if self.kind in ("wifi", "access", "fence"):
            return reverse("catalog:package_detail", kwargs={"kind": self.kind})
        return reverse("catalog:packages")


class WebsiteTranslation(models.Model):
    """Public website text only; never enter private customer information here."""
    source = models.TextField(help_text="Exact original public English text. Whitespace is normalized.")
    source_hash = models.CharField(max_length=64, unique=True, editable=False)
    swahili = models.TextField(blank=True, help_text="Reviewed Kiswahili translation. Leave blank to retain English.")
    is_active = models.BooleanField(default=True)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        ordering = ("id",)
        verbose_name = "Website translation"
        verbose_name_plural = "Website translations"

    def __str__(self):
        return self.source[:100]

    def clean(self):
        from hashlib import sha256
        from django.core.exceptions import ValidationError
        self.source = " ".join((self.source or "").split())
        if not self.source:
            raise ValidationError({"source": "Enter the original public text."})
        self.source_hash = sha256(self.source.encode("utf-8")).hexdigest()
        if type(self).objects.filter(source_hash=self.source_hash).exclude(pk=self.pk).exists():
            raise ValidationError({"source": "A translation already exists for this text."})

    def save(self, *args, **kwargs):
        from hashlib import sha256
        self.source = " ".join((self.source or "").split())
        self.source_hash = sha256(self.source.encode("utf-8")).hexdigest()
        if kwargs.get("update_fields") is not None:
            fields = set(kwargs["update_fields"])
            if "source" in fields:
                fields.add("source_hash")
            kwargs["update_fields"] = fields
        super().save(*args, **kwargs)
