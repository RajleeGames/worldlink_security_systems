from django.core.validators import MinValueValidator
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
