from django.db import models
from django.urls import reverse


class ProductCategory(models.Model):
    name = models.CharField(max_length=120)
    slug = models.SlugField(unique=True)
    description = models.TextField(blank=True)
    order = models.PositiveIntegerField(default=0)
    is_active = models.BooleanField(default=True)

    class Meta:
        ordering = ["order", "name"]
        verbose_name_plural = "Product categories"

    def __str__(self):
        return self.name


class Product(models.Model):
    category = models.ForeignKey(
        ProductCategory,
        related_name="products",
        on_delete=models.SET_NULL,
        null=True,
        blank=True,
    )
    name = models.CharField(max_length=140)
    slug = models.SlugField(unique=True)
    eyebrow = models.CharField(max_length=100, blank=True)
    short_description = models.CharField(max_length=260)
    overview = models.TextField()

    logo = models.ImageField(upload_to="products/logos/", blank=True, null=True)
    screenshot = models.ImageField(upload_to="products/screenshots/", blank=True, null=True)
    hero_image = models.ImageField(upload_to="products/heroes/", blank=True, null=True)

    demo_url = models.URLField(blank=True)
    primary_button_label = models.CharField(max_length=60, default="Request a demonstration")
    secondary_button_label = models.CharField(max_length=60, default="Get a quotation")
    secondary_button_url = models.CharField(max_length=240, blank=True)

    support_information = models.TextField(blank=True)
    seo_title = models.CharField(max_length=70, blank=True)
    seo_description = models.CharField(max_length=170, blank=True)

    is_featured = models.BooleanField(default=False)
    is_active = models.BooleanField(default=True)
    order = models.PositiveIntegerField(default=0)
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        ordering = ["order", "name"]

    def __str__(self):
        return self.name

    def get_absolute_url(self):
        return reverse("products:detail", kwargs={"slug": self.slug})

    @property
    def target_points(self):
        return self.points.filter(section=ProductPoint.Section.TARGET)

    @property
    def feature_points(self):
        return self.points.filter(section=ProductPoint.Section.FEATURE)

    @property
    def benefit_points(self):
        return self.points.filter(section=ProductPoint.Section.BENEFIT)

    @property
    def deployment_points(self):
        return self.points.filter(section=ProductPoint.Section.DEPLOYMENT)


class ProductPoint(models.Model):
    class Section(models.TextChoices):
        TARGET = "target", "Best for"
        FEATURE = "feature", "Feature"
        BENEFIT = "benefit", "Benefit"
        DEPLOYMENT = "deployment", "Deployment option"

    product = models.ForeignKey(Product, related_name="points", on_delete=models.CASCADE)
    section = models.CharField(max_length=20, choices=Section.choices)
    text = models.CharField(max_length=240)
    order = models.PositiveIntegerField(default=0)

    class Meta:
        ordering = ["section", "order", "id"]

    def __str__(self):
        return f"{self.product.name}: {self.text}"


class ProductImage(models.Model):
    product = models.ForeignKey(Product, related_name="images", on_delete=models.CASCADE)
    image = models.ImageField(upload_to="products/gallery/")
    title = models.CharField(max_length=120, blank=True)
    alt_text = models.CharField(max_length=180, blank=True)
    order = models.PositiveIntegerField(default=0)

    class Meta:
        ordering = ["order", "id"]

    def __str__(self):
        return self.title or f"{self.product.name} image"
