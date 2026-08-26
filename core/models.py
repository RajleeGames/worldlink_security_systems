from django.core.validators import (
    MaxValueValidator,
    MinValueValidator,
)
from django.db import models


class SiteSettings(models.Model):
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