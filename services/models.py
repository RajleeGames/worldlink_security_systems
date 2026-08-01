from django.db import models
from django.urls import reverse


ICON_CHOICES = [
    ("camera", "Camera"),
    ("network", "Network"),
    ("access", "Access control"),
    ("code", "Software"),
    ("shield", "Security shield"),
    ("location", "Location"),
    ("gate", "Automatic gate"),
    ("radio", "Communication"),
]


class ServiceCategory(models.Model):
    name = models.CharField(max_length=100)
    slug = models.SlugField(unique=True)
    description = models.TextField(blank=True)
    order = models.PositiveIntegerField(default=0)
    is_active = models.BooleanField(default=True)

    class Meta:
        ordering = ["order", "name"]
        verbose_name_plural = "Service categories"

    def __str__(self):
        return self.name


class Service(models.Model):
    category = models.ForeignKey(
        ServiceCategory,
        related_name="services",
        on_delete=models.SET_NULL,
        null=True,
        blank=True,
    )
    name = models.CharField(max_length=120)
    slug = models.SlugField(unique=True)
    short_description = models.CharField(max_length=240)
    overview = models.TextField()
    icon = models.CharField(max_length=30, choices=ICON_CHOICES, default="shield")
    image = models.ImageField(upload_to="services/", blank=True, null=True)
    primary_button_label = models.CharField(max_length=60, default="Request this service")
    is_featured = models.BooleanField(default=False)
    is_active = models.BooleanField(default=True)
    order = models.PositiveIntegerField(default=0)
    seo_title = models.CharField(max_length=70, blank=True)
    seo_description = models.CharField(max_length=170, blank=True)
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        ordering = ["order", "name"]

    def __str__(self):
        return self.name

    def get_absolute_url(self):
        return reverse("services:detail", kwargs={"slug": self.slug})

    @property
    def included_points(self):
        return self.points.filter(section=ServicePoint.Section.INCLUDED)

    @property
    def benefit_points(self):
        return self.points.filter(section=ServicePoint.Section.BENEFIT)

    @property
    def industry_points(self):
        return self.points.filter(section=ServicePoint.Section.INDUSTRY)

    @property
    def process_points(self):
        return self.points.filter(section=ServicePoint.Section.PROCESS)


class ServicePoint(models.Model):
    class Section(models.TextChoices):
        INCLUDED = "included", "What is included"
        BENEFIT = "benefit", "Benefit"
        INDUSTRY = "industry", "Industry served"
        PROCESS = "process", "Delivery process"

    service = models.ForeignKey(Service, related_name="points", on_delete=models.CASCADE)
    section = models.CharField(max_length=20, choices=Section.choices)
    text = models.CharField(max_length=240)
    order = models.PositiveIntegerField(default=0)

    class Meta:
        ordering = ["section", "order", "id"]

    def __str__(self):
        return f"{self.service.name}: {self.text}"


class ServiceImage(models.Model):
    service = models.ForeignKey(Service, related_name="images", on_delete=models.CASCADE)
    image = models.ImageField(upload_to="services/gallery/")
    title = models.CharField(max_length=120, blank=True)
    alt_text = models.CharField(max_length=180, blank=True)
    order = models.PositiveIntegerField(default=0)

    class Meta:
        ordering = ["order", "id"]

    def __str__(self):
        return self.title or f"{self.service.name} image"
