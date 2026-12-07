from django.core.exceptions import ValidationError
from django.core.validators import MinValueValidator, MaxValueValidator
from django.db import models
from django.urls import reverse
from django.utils.text import slugify


class CatalogCategory(models.Model):
    name = models.CharField(max_length=120, unique=True)
    slug = models.SlugField(max_length=140, unique=True, blank=True)
    description = models.CharField(max_length=240, blank=True)
    icon = models.CharField(
        max_length=60,
        blank=True,
        help_text="Optional icon key or short label, e.g. camera, network, access.",
    )
    image = models.ImageField(
        upload_to="catalog/categories/",
        blank=True,
        null=True,
    )
    order = models.PositiveIntegerField(default=0)
    is_active = models.BooleanField(default=True)

    class Meta:
        ordering = ("order", "name")
        verbose_name_plural = "Catalog categories"

    def __str__(self):
        return self.name

    def save(self, *args, **kwargs):
        if not self.slug:
            self.slug = slugify(self.name)
        super().save(*args, **kwargs)

    def get_absolute_url(self):
        return f"{reverse('catalog:shop')}?category={self.slug}"


class CatalogProduct(models.Model):
    class PriceMode(models.TextChoices):
        FIXED = "fixed", "Fixed price"
        FROM = "from", "Starting from"
        CONTACT = "contact", "Contact for price"

    class Availability(models.TextChoices):
        IN_STOCK = "in_stock", "In stock"
        LIMITED = "limited", "Limited stock"
        ORDER = "order", "Available on order"
        OUT = "out", "Out of stock"

    category = models.ForeignKey(
        CatalogCategory,
        on_delete=models.PROTECT,
        related_name="products",
    )
    name = models.CharField(max_length=180)
    slug = models.SlugField(max_length=200, unique=True, blank=True)
    brand = models.CharField(max_length=100, blank=True)
    sku = models.CharField(max_length=80, blank=True, db_index=True)
    model_number = models.CharField(max_length=120, blank=True)

    short_description = models.CharField(max_length=260)
    description = models.TextField(blank=True)
    key_features = models.TextField(
        blank=True,
        help_text="One feature per line.",
    )
    specifications = models.TextField(
        blank=True,
        help_text="One specification per line.",
    )

    price_mode = models.CharField(
        max_length=20,
        choices=PriceMode.choices,
        default=PriceMode.FIXED,
    )
    price = models.DecimalField(
        max_digits=14,
        decimal_places=2,
        null=True,
        blank=True,
        validators=[MinValueValidator(0)],
    )
    old_price = models.DecimalField(
        max_digits=14,
        decimal_places=2,
        null=True,
        blank=True,
        validators=[MinValueValidator(0)],
        help_text="Optional old price for a genuine promotion.",
    )

    flash_starts_at = models.DateTimeField(null=True, blank=True)
    flash_ends_at = models.DateTimeField(null=True, blank=True)
    best_seller = models.BooleanField(default=False)
    best_seller_evidence = models.CharField(max_length=240, blank=True, help_text="Internal reference to actual sales records supporting this label.")
    suggested_package = models.CharField(max_length=12, blank=True, choices=[("cctv", "CCTV"), ("wifi", "Wi-Fi"), ("access", "Access control"), ("fence", "Electric fence")])

    stock_quantity = models.PositiveIntegerField(
        null=True, blank=True,
        help_text="Actual available stock, counted by staff. Leave blank if unknown.",
    )
    stock_verified_at = models.DateTimeField(
        null=True, blank=True, editable=False,
        help_text="Time the quantity was last confirmed by staff.",
    )

    availability = models.CharField(
        max_length=20,
        choices=Availability.choices,
        default=Availability.IN_STOCK,
    )

    primary_image = models.ImageField(
        upload_to="catalog/products/",
        blank=True,
        null=True,
    )
    alt_text = models.CharField(max_length=180, blank=True)

    is_featured = models.BooleanField(default=False)
    is_new = models.BooleanField(default=False)
    is_active = models.BooleanField(default=True)
    order = models.PositiveIntegerField(default=0)

    seo_title = models.CharField(max_length=70, blank=True)
    seo_description = models.CharField(max_length=170, blank=True)

    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        ordering = ("order", "-is_featured", "name")
        indexes = [
            models.Index(fields=("is_active", "category")),
            models.Index(fields=("is_featured", "is_active")),
            models.Index(fields=("sku",)),
        ]

    def __str__(self):
        return self.name

    def save(self, *args, **kwargs):
        if not self.slug:
            base = slugify(self.name) or "product"
            candidate = base
            count = 2
            while CatalogProduct.objects.exclude(pk=self.pk).filter(slug=candidate).exists():
                candidate = f"{base}-{count}"
                count += 1
            self.slug = candidate
        super().save(*args, **kwargs)

    def get_absolute_url(self):
        return reverse("catalog:product_detail", kwargs={"slug": self.slug})

    def clean(self):
        super().clean()
        errors = {}
        if self.old_price is not None:
            if self.price_mode != self.PriceMode.FIXED or self.price is None:
                errors["old_price"] = "An old price is only valid for a fixed current price."
            elif self.old_price <= self.price:
                errors["old_price"] = "The genuine previous price must exceed the current price."
        if self.stock_quantity is not None:
            if self.stock_quantity == 0 and self.availability not in (self.Availability.OUT, self.Availability.ORDER):
                errors["availability"] = "Zero stock requires Out of stock or Available on order."
            elif self.stock_quantity > 0 and self.availability not in (self.Availability.IN_STOCK, self.Availability.LIMITED):
                errors["availability"] = "Positive stock requires In stock or Limited stock."
        if bool(self.flash_starts_at) != bool(self.flash_ends_at):
            errors["flash_ends_at"] = "Set both start and end times."
        elif self.flash_starts_at and self.flash_ends_at and self.flash_ends_at <= self.flash_starts_at:
            errors["flash_ends_at"] = "End time must be later than start time."
        if self.flash_starts_at and not self.saving_amount:
            errors["flash_starts_at"] = "A flash deal requires a genuine fixed-price discount."
        if self.best_seller and not self.best_seller_evidence.strip():
            errors["best_seller_evidence"] = "Enter supporting sales evidence before using the best seller label."
        if errors:
            raise ValidationError(errors)

    @property
    def saving_amount(self):
        if (self.price_mode == self.PriceMode.FIXED and self.price is not None
                and self.old_price is not None and self.old_price > self.price):
            return self.old_price - self.price
        return None

    @property
    def saving_percent(self):
        return int(self.saving_amount * 100 / self.old_price) if self.saving_amount and self.old_price else 0

    @property
    def stock_is_fresh(self):
        from datetime import timedelta
        from django.utils import timezone
        now = timezone.now()
        return (self.stock_quantity is not None and self.stock_verified_at is not None
                and now - timedelta(days=7) <= self.stock_verified_at <= now)

    @property
    def public_stock_status(self):
        if self.stock_quantity is None:
            return self.availability
        if not self.stock_is_fresh:
            return "unknown"
        if self.stock_quantity == 0:
            return self.Availability.ORDER if self.availability == self.Availability.ORDER else self.Availability.OUT
        if self.availability not in (self.Availability.IN_STOCK, self.Availability.LIMITED):
            return "unknown"
        return self.Availability.LIMITED if self.stock_quantity <= 5 else self.availability

    @property
    def public_stock_label(self):
        from django.utils.translation import get_language
        from core.website_language import translate_text
        status = self.public_stock_status
        if (status == self.Availability.LIMITED and self.stock_is_fresh
                and 1 <= self.stock_quantity <= 5):
            if (get_language() or "en").split("-")[0] == "sw":
                return f"Kimebaki kifaa {self.stock_quantity}" if self.stock_quantity == 1 else f"Vimebaki vifaa {self.stock_quantity} tu"
            return f"Only {self.stock_quantity} left in stock"
        labels = {"in_stock": "In stock", "limited": "Limited stock", "order": "Available on order", "out": "Out of stock", "unknown": "Confirm availability"}
        return translate_text(labels.get(status, "Confirm availability"))

    @property
    def active_flash_deal(self):
        from django.utils import timezone
        now = timezone.now()
        return bool(self.saving_amount and self.flash_starts_at and self.flash_ends_at
                    and self.flash_starts_at <= now < self.flash_ends_at
                    and self.public_stock_status in (self.Availability.IN_STOCK, self.Availability.LIMITED))

    @property
    def public_best_seller(self):
        return bool(self.best_seller and self.best_seller_evidence.strip())

    @property
    def feature_list(self):
        return [x.strip() for x in (self.key_features or "").splitlines() if x.strip()]

    @property
    def specification_list(self):
        return [x.strip() for x in (self.specifications or "").splitlines() if x.strip()]


class CatalogProductImage(models.Model):
    product = models.ForeignKey(
        CatalogProduct,
        on_delete=models.CASCADE,
        related_name="gallery",
    )
    image = models.ImageField(upload_to="catalog/products/gallery/")
    alt_text = models.CharField(max_length=180, blank=True)
    order = models.PositiveIntegerField(default=0)

    class Meta:
        ordering = ("order", "id")

    def __str__(self):
        return f"{self.product.name} image {self.pk or ''}".strip()


class SoftwarePricing(models.Model):
    """
    Adds commercial pricing to the EXISTING products.Product model without
    rewriting or duplicating the WorldLink software catalogue.
    """
    product = models.OneToOneField(
        "products.Product",
        on_delete=models.CASCADE,
        related_name="catalog_pricing",
    )
    show_price = models.BooleanField(default=True)
    minimum_price = models.DecimalField(
        max_digits=14,
        decimal_places=2,
        null=True,
        blank=True,
        validators=[MinValueValidator(0)],
    )
    maximum_price = models.DecimalField(
        max_digits=14,
        decimal_places=2,
        null=True,
        blank=True,
        validators=[MinValueValidator(0)],
    )
    price_note = models.CharField(
        max_length=180,
        blank=True,
        default="Final price depends on users, modules, branches and customization.",
    )
    billing_note = models.CharField(
        max_length=160,
        blank=True,
        help_text="Example: One-time setup + optional annual support.",
    )
    is_featured_in_shop = models.BooleanField(default=False)
    order = models.PositiveIntegerField(default=0)

    class Meta:
        ordering = ("order", "product__name")
        verbose_name_plural = "Software pricing"

    def __str__(self):
        return f"Pricing — {self.product.name}"

    @property
    def has_range(self):
        return self.minimum_price is not None and self.maximum_price is not None


class CatalogEnquiry(models.Model):
    class ItemType(models.TextChoices):
        HARDWARE = "hardware", "Hardware product"
        SOFTWARE = "software", "Software / digital solution"
        GENERAL = "general", "General shop enquiry"

    item_type = models.CharField(
        max_length=20,
        choices=ItemType.choices,
        default=ItemType.GENERAL,
    )
    hardware_product = models.ForeignKey(
        CatalogProduct,
        on_delete=models.SET_NULL,
        null=True,
        blank=True,
        related_name="enquiries",
    )
    software_product = models.ForeignKey(
        "products.Product",
        on_delete=models.SET_NULL,
        null=True,
        blank=True,
        related_name="shop_enquiries",
    )

    name = models.CharField(max_length=140)
    phone = models.CharField(max_length=40)
    email = models.EmailField(blank=True)
    company = models.CharField(max_length=160, blank=True)
    quantity = models.PositiveIntegerField(default=1)
    message = models.TextField(blank=True)

    is_read = models.BooleanField(default=False)
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        ordering = ("-created_at",)

    @property
    def reference(self):
        if not self.pk:
            return "WL-SHOP"
        return f"WL-SHOP-{self.pk:06d}"

    @property
    def item_name(self):
        if self.hardware_product_id and self.hardware_product:
            return self.hardware_product.name
        if self.software_product_id and self.software_product:
            return self.software_product.name
        return "General shop enquiry"

    def __str__(self):
        return f"{self.reference} — {self.name} — {self.item_name}"


class CatalogProductReview(models.Model):
    product = models.ForeignKey(CatalogProduct, on_delete=models.CASCADE, related_name="shop_reviews")
    customer_name = models.CharField(max_length=120)
    rating = models.PositiveSmallIntegerField(validators=[MinValueValidator(1), MaxValueValidator(5)])
    review_text = models.TextField(max_length=2000)
    purchase_reference = models.CharField(max_length=120, blank=True, help_text="Private invoice or sale reference. Never shown on the website.")
    verified_purchase = models.BooleanField(default=False)
    is_published = models.BooleanField(default=False, help_text="Publish only genuine feedback with permission.")
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        ordering = ("-created_at", "-pk")
        constraints = [models.CheckConstraint(condition=models.Q(rating__gte=1, rating__lte=5), name="catalog_review_rating_1_5")]

    def clean(self):
        super().clean()
        if self.verified_purchase and not self.purchase_reference.strip():
            raise ValidationError({"purchase_reference": "Enter the confirmed purchase reference before marking this review verified."})

    @property
    def public_verified(self):
        return bool(self.verified_purchase and self.purchase_reference.strip())

    @property
    def filled_stars(self):
        return "★" * self.rating

    @property
    def empty_stars(self):
        return "★" * (5 - self.rating)

    def __str__(self):
        return f"{self.product} — {self.customer_name}"
